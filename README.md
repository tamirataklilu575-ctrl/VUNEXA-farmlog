# VUNEXA FarmLog

**Smarter Farming. Stronger Africa.**

Farm cash records from plain sentences in English or Amharic.

**Live demo:** https://vunexa-farmlog.onrender.com/
(Free hosting: the first visit after a quiet period may take about a minute.)

## Problem
Many smallholder farmers have no clear record of what they spend and earn.

## How it works
1. Type a sentence, e.g. "I paid 3,500 ETB for fertilizer today."
2. The app extracts type, category, amount and date.
3. You review and confirm. Nothing is saved without confirmation.
4. See income, expenses, cash balance, history and CSV export.

Missing amounts are asked for, never guessed. Plans, loans and unpaid sales are not recorded.

## Tech
React, Vite, FastAPI, Docker, Render. Records stay in your browser.

## Run locally
Backend:

    cd backend
    python -m venv .venv
    .venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    pytest
    uvicorn app.main:app --reload

Frontend (second terminal):

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173

## Limitations
- Extraction is rule-based; there is no trained model yet.
- The 30-example validation set was known while writing the rules, so it is not an accuracy claim.
- English number words ("five hundred") are not understood.
- Not tested with farmers. Cash balance is not profit.

## AI disclosure
Code and test sentences were written with help from Claude (Anthropic).