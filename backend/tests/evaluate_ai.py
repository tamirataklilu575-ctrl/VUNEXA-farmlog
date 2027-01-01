import json, sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
from app.extractor import extract
from app.ai import predict, enhance

data = json.loads((Path(__file__).parent/"data/farmlog_validation_30.json").read_text(encoding="utf-8"))
today = date.fromisoformat(data["reference_date"])
n = rules = model = 0
for e in data["examples"]:
    got = extract(e["input"], today)
    if len(got["records"]) == len(e["expected"]):
        for g, x in zip(got["records"], e["expected"]):
            if x["category"] and x["record_type"]:
                n += 1
                rules += g["category"] == x["category"]
                model += predict(g["description"], x["record_type"])[0] == x["category"]
print(f"Version 2 categories: rules {rules}/{n}, model alone {model}/{n}")

# Words the rules do not list. "seen": in the training list. "new": not in it.
CASES = {"seen": [("I paid 900 birr for compost","fertilizer"),("I bought a hoe for 300 birr","equipment"),
  ("Paid 1200 birr for a lorry","transport"),("I sold a heifer for 20000 birr","livestock_sales"),
  ("ለፍግ 700 ብር ከፈልኩ","fertilizer"),("ዶማ በ350 ብር ገዛሁ","equipment"),("ምስር ሸጬ 4000 ብር አገኘሁ","crop_sales")],
 "new": [("I paid 500 birr for insecticide","pesticide"),("I bought a wheelbarrow for 2500 birr","equipment"),
  ("Paid 800 birr to harvesters","labor"),("I sold peas for 3000 birr","crop_sales"),
  ("ለወፍ ጠባቂ 600 ብር ከፈልኩ","labor"),("መንሽ በ250 ብር ገዛሁ","equipment"),("ሰሊጥ ሸጬ 9000 ብር አገኘሁ","crop_sales")]}
for name, cases in CASES.items():
    r = h = 0
    for text, want in cases:
        got = extract(text, today)
        r += bool(got["records"]) and got["records"][0]["category"] == want
        h += any(rec["category"] == want for rec in enhance(got)["records"][:1])
    print(f"{name} words: rules {r}/{len(cases)}, with AI {h}/{len(cases)}")