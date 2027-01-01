from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

def post(text):
    return client.post("/api/extract", json={"text": text, "reference_date": "2026-12-29"}).json()

def test_two_expenses():
    r = post("Today I spent 3,500 ETB on fertilizer and 1,200 ETB on labor.")
    assert [x["amount"] for x in r["records"]] == [3500, 1200]

def test_missing_amount_is_not_zero():
    r = post("ዘር ገዛሁ።")
    assert r["decision"] == "clarify" and r["records"][0]["amount"] is None

def test_loan_rejected():
    assert post("I received a 10,000 birr loan.")["decision"] == "reject"

def test_never_offer_unfinished_or_mixed_dates():
    for text in ("I did not pay 500 birr for labor.", "ለዘር 500 ብር አልከፈልኩም።",
                 "I will pay 900 birr for transport tomorrow.",
                 "Paid 1,000 birr for seeds yesterday and sold eggs for 200 birr today."):
        assert post(text)["decision"] != "accept", text
def test_ai_suggestion_needs_confirmation():
    r = post("I paid 900 birr for compost")
    assert r["decision"] == "clarify" and r["records"][0]["ai_suggested"]