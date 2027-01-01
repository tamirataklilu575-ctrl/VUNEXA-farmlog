"""Small category classifier, trained at startup. It only suggests; the user decides."""
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from .extractor import EXPENSE, ANIMALS, PRODUCTS, CROPS, has
from .text import norm

# label: (English words, Amharic words). | separates items
WORDS = {
 "seeds": ("seeds|seedlings|improved seed", "ዘር|ምርጥ ዘር|ችግኝ"),
 "fertilizer": ("fertilizer|urea|compost|manure", "ማዳበሪያ|ዩሪያ|ኮምፖስት|ፍግ"),
 "pesticide": ("pesticide|herbicide|weed killer|insect spray", "ፀረ አረም|ፀረ ተባይ|የተባይ መርጫ"),
 "labor": ("workers|harvest helpers|day labourers|men to plough", "ሠራተኞች|አጫጆች|የቀን ሠራተኛ|አራሚዎች"),
 "meals": ("lunch|dinner|bread and coffee for helpers|food", "ምሳ|እራት|ዳቦ እና ቡና|ምግብ"),
 "transport": ("lorry|truck|donkey cart|bus fare|delivery", "መኪና ጭነት|ጋሪ|ማጓጓዣ|የአውቶቡስ ትኬት"),
 "irrigation": ("irrigation water|water pump fuel|diesel for watering", "የመስኖ ውሃ|የፓምፕ ነዳጅ|ናፍጣ ለመስኖ"),
 "equipment": ("hoe|axe|shovel|plough|sprayer repair|sacks", "ዶማ|መጥረቢያ|አካፋ|ማረሻ|ጆንያ|የመርጫ ጥገና"),
 "land_rent": ("land rent|leased a plot|rent for farmland", "የመሬት ኪራይ|የእርሻ መሬት ኮንትራት"),
 "feed": ("animal feed|hay|straw|bran for cattle", "የከብት መኖ|ገለባ|ድርቆሽ|ፋጉሎ"),
 "veterinary": ("vet visit|vaccine for cattle|animal medicine", "የከብት ክትባት|የእንስሳት ሕክምና|የከብት መድኃኒት"),
 "crop_sales": ("teff|wheat|maize|lentils|beans|cabbage|chickpeas", "ጤፍ|ስንዴ|ምስር|ባቄላ|ጎመን|ሽምብራ"),
 "livestock_sales": ("ox|heifer|calf|sheep|goat|chickens", "በሬ|ጊደር|ጥጃ|በግ|ፍየል|ዶሮ"),
 "livestock_product_sales": ("milk|eggs|butter|cheese|hides", "ወተት|እንቁላል|ቅቤ|አይብ|ቆዳ"),
 "equipment_rental": ("rented out my pump|hired out my oxen for ploughing", "ፓምፔን አከራየሁ|በሬዎቼን ለእርሻ አከራየሁ"),
}
INCOME = {"crop_sales", "livestock_sales", "livestock_product_sales", "equipment_rental"}
EXP_T = ("I paid for {w}|bought {w}|spent money on {w}|{w}", "ለ{w} ብር ከፈልኩ|{w} ገዛሁ|ለ{w} አወጣሁ|{w}")
INC_T = ("I sold {w}|earned from selling {w}|got money for {w}|{w}", "{w} ሸጥኩ|{w} ሸጬ ብር አገኘሁ|ከ{w} ሽያጭ ተቀበልኩ|{w}")
THRESHOLD = 0.35

def clean(t):
    return re.sub(r"\d+|ብር|\bbirr\b|\betb\b", " ", norm(t))

def _train():
    X, y = [], []
    for label, langs in WORDS.items():
        for words, temps in zip(langs, INC_T if label in INCOME else EXP_T):
            for w in words.split("|"):
                for t in temps.split("|"):
                    X.append(clean(t.format(w=w))); y.append(label)
    model = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True),
                          LogisticRegression(C=20, max_iter=2000))
    return model.fit(X, y)

MODEL = _train()

def predict(text, record_type):
    """Best category allowed for this record type, with its probability."""
    probs = MODEL.predict_proba([clean(text)])[0]
    return max(((c, p) for c, p in zip(MODEL.classes_, probs) if (c in INCOME) == (record_type == "income")),
               key=lambda x: x[1])

def enhance(result):
    if result["decision"] == "reject":
        return result
    for r in result["records"]:
        text = r["description"]
        # A rule keyword with no category means the rules left it open on purpose
        known = any(has(text, w) for w in [*EXPENSE.values(), ANIMALS, PRODUCTS, CROPS])
        if r["category"] or not r["record_type"] or known:
            continue
        label, p = predict(text, r["record_type"])
        if p >= THRESHOLD:
            r["category"], r["ai_suggested"] = str(label), True
    if any(r.get("ai_suggested") for r in result["records"]):
        codes = [c for c in result["codes"] if c != "missing_category" or any(not r["category"] for r in result["records"])]
        result["codes"] = codes + ["ai_suggested"]
        result["decision"] = "clarify"  # AI output is never accepted silently
    return result