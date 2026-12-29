import re
from datetime import date
from .text import norm, words_to_digits, find_date

def N(s): return [norm(w) for w in s.split("|")]
# Order matters: the first match wins for the more specific meaning
EXPENSE = {
 "meals": N("lunch|food for|breakfast|ምሳ|ቁርስ"),
 "feed": N("feed|fodder|መኖ"),
 "veterinary": N("veterinary|vet|vaccine|እንስሳት ሕክምና|ክትባት"),
 "land_rent": N("land rent|የመሬት ኪራይ"),
 "irrigation": N("irrigation|pump fuel|water fee|ነዳጅ|መስኖ"),
 "equipment": N("plough|plow|pump|tool|tools|repair|repairing|sickle|ማረሻ|ጥገና|ማጭድ|ፓምፕ"),
 "transport": N("transport|truck|cart|ማጓጓዣ|ጋሪ|ትራንስፖርት"),
 "seeds": N("seed|seeds|ዘር"),
 "fertilizer": N("fertilizer|urea|dap|ማዳበሪያ"),
 "pesticide": N("pesticide|herbicide|ፀረ-ተባይ|ተባይ ማጥፊያ|መድሀኒት ርጭት"),
 "labor": N("labor|labour|workers|wages|weeding|ሠራተኛ|ጉልበት"),
}
ANIMALS = N("ox|oxen|cow|sheep|goat|chicken|donkey|በሬ|ላም|በግ|ፍየል|ዶሮ|አህያ")
PRODUCTS = N("milk|egg|eggs|butter|honey|ወተት|እንቁላል|ቅቤ|ማር")
CROPS = N("teff|wheat|maize|corn|barley|sorghum|coffee|onion|onions|potato|tomato|ጤፍ|ስንዴ|በቆሎ|ገብስ|ማሽላ|ቡና|ሽንኩርት|ድንች|ቲማቲም")
SALE = N("sold|sell|selling|sale|earned|ሸጥ|ሸጬ|ሽያጭ")
SPEND = N("paid|pay|spent|bought|buy|cost|ከፈል|ከፍያ|አወጣ|ገዛ|ሰጠሁ")
RECEIVED = N("received|got|ተቀበል|አገኘ")
RENT_OUT = N("renting out|rented out|rent out|አከራይ|አከራየ")
PLAN = N("plan to|going to|will buy|will sell|next week|next month|አስቤ|አቅጃ|ለመግዛት|ለመሸጥ|በሚቀጥለው")
LOAN = N("loan|borrowed|repaid|savings|ብድር|ተበደር|ቁጠባ")
GIFT = N("for free|as a gift|በነጻ|በነፃ|ስጦታ")
PRICE = N("price of|price is|ዋጋ")
FUTURE = r"\bwill\b|\btomorrow\b|(?:^|\s)ነገ(?=\s|$)|እከፍላለሁ|እገዛለሁ|እሸጣለሁ"
NEGATED = r"\bdid not\b|\bdidn't\b|\bnever\b|አል(?:ከፈል|ገዛ|ሰጠ|ሸጥ)"
UNPAID = N("not paid|has not paid|hasn't paid|not yet paid|on credit|አልከፈለ|በዱቤ|አልተከፈለ")
PER_UNIT = N("each|per quintal|per kilo|እያንዳንዱ|ኩንታሉን|ኪሎውን|አንዱን")

def has(t, words):
    # English needs whole words; Amharic attaches prefixes and suffixes
    return any(re.search(rf"\b{re.escape(w)}\b", t) if w.isascii() else w in t for w in words)

NUM = r"\d+(?:\.\d+)?"
CUR = r"(?:ብር|birr|etb)"

def amounts(c):
    """Return (amount, currency_stated, ambiguous)"""
    if re.search(rf"{NUM}\s*(?:or|ወይም|to|-)\s*{NUM}", c):
        return None, True, True
    found = re.findall(rf"({NUM})\s*{CUR}|(?:etb|ብር)\s*({NUM})", c)
    if found:
        return float(found[0][0] or found[0][1]), True, len(found) > 1
    bare = [float(x) for x in re.findall(NUM, c) if float(x) >= 100]
    return (bare[0], False, len(bare) > 1) if bare else (None, False, False)

def classify(c):
    if has(c, RENT_OUT): return "income", "equipment_rental"
    sale = has(c, SALE)
    if sale or has(c, RECEIVED):
        if has(c, PRODUCTS): return "income", "livestock_product_sales"
        if has(c, ANIMALS): return "income", "livestock_sales"
        if has(c, CROPS): return "income", "crop_sales"
        return ("income" if sale else None), None
    cats = [k for k, words in EXPENSE.items() if has(c, words)]
    if len(cats) > 1 and cats[0] in ("seeds", "fertilizer"):
        return "expense", None      # one payment shared by two inputs
    return ("expense" if cats or has(c, SPEND) else None), (cats[0] if cats else None)

def extract(text: str, today: date):
    t = norm(text)
    t = re.sub(r"(?<=\d),(?=\d{3})", "", t)
    d, t, vague = find_date(t, today)
    t = words_to_digits(t)
    result = lambda decision, status, records, codes: dict(
        decision=decision, cash_status=status, records=records, codes=codes)
    for words, code in ((PLAN,"future_plan"), (LOAN,"financing"), (GIFT,"no_money")):
        if has(t, words):
            return result("reject", "none", [], [code])
    if has(t, PRICE) and not has(t, SALE+SPEND):
        return result("reject", "none", [], ["price_only"])
    if re.search(FUTURE, t):
        return result("reject", "none", [], ["future_plan"])
    unpaid = has(t, UNPAID)
    if not unpaid and re.search(NEGATED, t):
        return result("reject", "none", [], ["not_done"])
    if unpaid:
        t = re.split(r"\bbut\b|ግን", t)[0]

    records, codes = [], set()
    for clause in re.split(r"[፣;,።]|\.(?!\d)|\band\b|\bbut\b|\sእና\s", t):
        clause = clause.strip()
        if not clause: continue
        kind, cat = classify(clause)
        amount, stated, ambiguous = amounts(clause)
        verb = has(clause, SALE+SPEND+RECEIVED+RENT_OUT)
        if amount == 0: continue
        if amount is None and not (verb and (cat or kind)):
            if cat and records and len(clause.split()) <= 2:
                records[-1]["category"] = None
                codes.add("missing_category")
            continue
        if has(clause, PER_UNIT): amount = None; codes.add("per_unit")
        if ambiguous: amount = None; codes.add("unclear_amount")
        if amount is not None and not stated:
            codes.add("no_currency")
            if not verb: kind = None
        if amount is None: codes.add("missing_amount")
        if kind is None: codes.add("missing_type")
        elif cat is None: codes.add("missing_category")
        records.append(dict(record_type=kind, category=cat, amount=amount,
            currency="ETB", date=d.isoformat() if d else None, description=clause))
    if unpaid:
        return result("reject", "unpaid", records, ["unpaid"])
    if not records:
        return result("clarify", "unclear", [], ["not_understood"])
    if vague: codes.add("unclear_date")
    if d and d > today: codes.add("future_date")
    unclear = bool(codes & {"missing_type", "unclear_amount", "no_currency"})
    return result("clarify" if codes else "accept",
                  "unclear" if unclear else "completed", records, sorted(codes))
