import json, sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
from app.extractor import extract

path = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent/"data/farmlog_validation_30.json"
data = json.loads(Path(path).read_text(encoding="utf-8"))
today = date.fromisoformat(data["reference_date"])
FIELDS = ("record_type", "category", "amount", "date")
ok, unsafe = 0, []
for e in data["examples"]:
    got = extract(e["input"], today)
    bad = [k for k in ("decision", "cash_status") if got[k] != e[k]]
    if len(got["records"]) != len(e["expected"]):
        bad.append("count")
    else:
        bad += [f for g, x in zip(got["records"], e["expected"]) for f in FIELDS if g[f] != x[f]]
    ok += not bad
    if got["decision"] == "accept" and (e["decision"] != "accept" or set(bad) & {*FIELDS, "count"}):
        unsafe.append(e["id"])
    if bad: print(e["id"], "differs in", bad)
print(f"Exact matches: {ok}/{len(data['examples'])}")
print("Wrongly offered for saving:", unsafe or "none")
