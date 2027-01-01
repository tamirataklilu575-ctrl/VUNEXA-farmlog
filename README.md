<p align="center"><img src="frontend/public/favicon.svg" width="96" alt="VUNEXA logo"></p>
<h1 align="center">VUNEXA FarmLog</h1>
<p align="center"><b>Smarter Farming. Stronger Africa.</b></p>
<p align="center">Write what you bought or sold, in English or Amharic. Get clean farm cash records.</p>
<p align="center"><a href="https://vunexa-farmlog.onrender.com/"><b>▶ Open the live demo</b></a></p>

> Free hosting: the first visit after a quiet period may take about a minute.

## Try it in 30 seconds

| Click this example | What you will see |
|---|---|
| Two expenses | One sentence becomes two records |
| Amharic | Amharic text is understood |
| AI suggestion | The model suggests a category and asks you to check it |
| Missing amount | The app asks instead of guessing |
| Loan (not recorded) | Out-of-scope entries are refused |

## The problem

Without records, a farmer cannot easily see where money goes. One
[programme in north-west Ethiopia](https://wur.nl/en/show/pillar-1-cost-recording-and-calculating.htm)
reports that most sesame farmers it works with do not analyse their farm finances.

## How it works

```mermaid
flowchart LR
  A[Plain sentence] --> B[Rules: amount, date, status]
  B --> C[AI: suggest missing category]
  C --> D[You review and confirm]
  D --> E[Totals, chart, history, CSV]
```

**Principles:** nothing is saved without confirmation, amounts are never invented,
and cash balance is never presented as profit.

## The AI part

A small scikit-learn model (character n-grams and logistic regression), trained at startup.
It runs on free hosting with no paid API. It only suggests a category when the rules find none.

| Small test, written by the developer | Rules only | With AI |
|---|---|---|
| 7 words from the training list | 0/7 | 7/7 |
| 7 words new to the model | 0/7 | 3/7 |

This is not an independent accuracy measurement. Reproduce it: `python tests/evaluate_ai.py`

## Built with

React · Vite · FastAPI · scikit-learn · Docker · Render

## Run locally

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
uvicorn app.main:app --reload
```

Frontend, in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Limitations

- Rules and training words cover only part of how people speak.
- English number words such as "five hundred" are not understood.
- Records stay in one browser; there is no account or backup.
- Loans, savings and gifts are not tracked.
- Not yet validated with farmers.

## Next steps

Test with farmers, and improve the model using real Amharic phrasing.

## AI disclosure

Code, test sentences and documentation were written with help from Claude (Anthropic).
