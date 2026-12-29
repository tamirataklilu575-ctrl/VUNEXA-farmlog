# VUNEXA FarmLog
Natural-language farm cash records in Amharic and English. Cash balance is not profit.

## Backend
    cd backend
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    pytest
    python tests/evaluate.py
    uvicorn app.main:app --reload    # http://localhost:8000/docs

## Current state and limits
- The extractor is rule based. No trained model and no paid API yet.
- The 30-example set was known while writing the rules, so its score is not an accuracy claim.
- English number words ("five hundred") are not read; the app asks instead.
- Loans, savings and gifts are not tracked. Records are not yet saved.

## AI disclosure
The code and test sentences were written with help from Claude (Anthropic).
