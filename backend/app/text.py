import re
from datetime import date, timedelta
# Fold Amharic letters that sound the same (ሠ/ሰ, ሐ/ኀ/ሀ, ዐ/አ, ፀ/ጸ)
_FOLD = {}
for src, dst in (("ሠ","ሰ"),("ሐ","ሀ"),("ኀ","ሀ"),("ዐ","አ"),("ፀ","ጸ")):
    for i in range(7):
        _FOLD[ord(src)+i] = ord(dst)+i
def norm(s: str) -> str:
    return s.translate(_FOLD).lower()

UNITS = {norm(w): n for n, w in enumerate("አንድ ሁለት ሦስት አራት አምስት ስድስት ሰባት ስምንት ዘጠኝ".split(), 1)}
TENS = {norm(w): n*10 for n, w in enumerate("አስር ሃያ ሠላሳ አርባ ሃምሳ ስልሳ ሰባ ሰማንያ ዘጠና".split(), 1)}
TENS[norm("አሥራ")] = 10
WORDS = {**UNITS, **TENS, "መቶ": 100, "ሺ": 1000, "ሺህ": 1000, "ተኩል": 0.5}

def words_to_digits(s: str) -> str:
    out, total, cur, scale, active = [], 0, 0, 1, False
    def flush():
        nonlocal total, cur, scale, active
        if active:
            out.append(str(int(total+cur)))
        total, cur, scale, active = 0, 0, 1, False
    for tok in s.split():
        v = WORDS.get(tok)
        if v is None:
            flush(); out.append(tok); continue
        active = True
        if v == 1000: total += (cur or 1)*1000; cur, scale = 0, 1000
        elif v == 100: cur, scale = (cur or 1)*100, 100
        elif v == 0.5: cur += scale*0.5
        else: cur += v
    flush()
    return " ".join(out)

MONTHS = [norm(m) for m in "መስከረም ጥቅምት ኅዳር ታኅሣሥ ጥር የካቲት መጋቢት ሚያዝያ ግንቦት ሰኔ ሐምሌ ነሐሴ".split()]

def ethiopian_to_gregorian(y: int, m: int, d: int) -> date:
    # Ethiopian new year is 11 Sept, or 12 Sept before a Gregorian leap year
    gy = y + 7
    new_year = date(gy, 9, 12 if (gy+1) % 4 == 0 else 11)
    return new_year + timedelta(days=30*(m-1)+d-1)

def find_date(t: str, today: date):
    """Return (date or None, text without the date, vague?)"""
    marks = r"ዛሬ|\btoday\b|ትናንት|\byesterday\b|\d{4}-\d{2}-\d{2}|(?:%s)\s+\d{1,2}" % "|".join(MONTHS)
    if len(set(re.findall(marks, t))) > 1:
        return None, re.sub(marks, " ", t), True   # several dates: ask, never guess
    for words, delta in ((("ዛሬ", "today"), 0), (("ትናንት", "yesterday"), 1)):
        for w in words:
            if w in t:
                return today-timedelta(delta), t.replace(w, " "), False
    iso = re.search(r"\d{4}-\d{2}-\d{2}", t)
    if iso:
        try:
            return date.fromisoformat(iso[0]), t.replace(iso[0], " "), False
        except ValueError:
            return None, t, True
    for m, name in enumerate(MONTHS, 1):
        hit = re.search(name + r"\s+(\d{1,2})(?:\s*ቀን)?", t)
        if hit and 1 <= int(hit[1]) <= 30:
            y = today.year - 7
            g = ethiopian_to_gregorian(y, m, int(hit[1]))
            if g > today:
                g = ethiopian_to_gregorian(y-1, m, int(hit[1]))
            return g, t.replace(hit[0], " "), False
    vague = any(w in t for w in ("last week", "last month", "ባለፈው"))
    return None, t, vague
