import logging
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .extractor import extract

try:
    from .ai import enhance
except Exception:  # if the model cannot load, the rules keep working
    logging.exception("AI model unavailable")
    enhance = None

MESSAGES = {
    "future_plan": ("ይህ ዕቅድ ነው፤ አልተመዘገበም።", "This is a plan, so it was not recorded."),
    "financing": ("ብድር እና ቁጠባ አይመዘገቡም።", "Loans and savings are not tracked."),
    "no_money": ("የገንዘብ እንቅስቃሴ የለም።", "No money changed hands."),
    "not_done": ("ያልተፈጸመ ግብይት አይመዘገብም።", "This did not happen, so it was not recorded."),
    "price_only": ("ይህ የዋጋ መረጃ እንጂ ግብይት አይደለም።", "This is a price, not a transaction."),
    "unpaid": ("ገንዘቡ ሲከፈል ይመዝግቡ።", "Record this after the money is paid."),
    "missing_amount": ("ስንት ብር ነው?", "How much was it in birr?"),
    "missing_category": ("ለምን ነበር?", "What was it for?"),
    "missing_type": ("ወጪ ነው ወይስ ገቢ?", "Is this an expense or income?"),
    "unclear_amount": ("ትክክለኛውን መጠን ይጻፉ።", "Enter the exact amount."),
    "per_unit": ("ጠቅላላው ስንት ብር ነው?", "What was the total amount?"),
    "no_currency": ("ይህ በብር ነው?", "Is this amount in birr?"),
    "unclear_date": ("ቀኑ መቼ ነበር?", "What was the date?"),
    "ai_suggested": ("AI የጠቆመውን ምድብ ያረጋግጡ።", "AI suggested a category. Please check it."),
    "future_date": ("ቀኑ ወደፊት ነው፤ ያረጋግጡ።", "The date is in the future; please check."),
    "not_understood": ("አልተረዳሁትም። መጠኑን እና ምክንያቱን ይጻፉ።",
                       "Not understood. Write the amount and what it was for."),
}


class ExtractRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)
    reference_date: date | None = None


app = FastAPI(title="VUNEXA FarmLog")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/extract")
def extract_route(req: ExtractRequest):
    today = req.reference_date or datetime.now(ZoneInfo("Africa/Addis_Ababa")).date()
    out = extract(req.text, today)
    if enhance:
        try:
            out = enhance(out)
        except Exception:
            logging.exception("AI suggestion failed")
    out["messages"] = [dict(code=c, am=MESSAGES[c][0], en=MESSAGES[c][1]) for c in out.pop("codes")]
    return out


# In production, serve the built React app from the same service (keep this last)
DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if DIST.is_dir():
    app.mount("/", StaticFiles(directory=DIST, html=True), name="web")