# Assignment 05 - AI Smart Expense Assistant

Answers questions about monthly spending and budget. All calculations are done in **Python** inside 4 custom tools, the LLM only decides which tools to call and explains the result. Built with LangChain `create_agent` + Gemini + **FastAPI**.

## Setup

```bash
python -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then put your real key(s) in .env
```

`.env` needs:
- `GEMINI_API_KEY` - Gemini API key
- `GEMINI_MODEL` - model name (default `gemini-3.5-flash-lite`)

## Run

```bash
python app.py
```

Server runs on `http://localhost:8005` (change with `PORT` in .env).
Interactive docs (Swagger) at `http://localhost:8005/docs`.

## Endpoint

`POST /expenses/chat`

```json
{ "prompt": "Where am I spending the most money and how much budget is left?" }
```

Response:
```json
{ "response": "Shopping is your highest spending category at INR 5,500. You have spent INR 13,500 of your INR 20,000 budget, leaving INR 6,500..." }
```

## Status codes

| Code | When |
| --- | --- |
| 200 | `{"response": "..."}` |
| 400 | Missing / empty / wrong type fields (`{"error": "..."}`) |
| 502 | Gemini call failed or returned empty text |

## Tools

| Tool | Input | Output |
| --- | --- | --- |
| `get_total_expenses` | none | total spent |
| `get_category_expenses` | `category: str` | category total, or `found: false` |
| `get_expense_breakdown` | none | totals per category (highest first) |
| `get_budget_status` | `proposedAmount: float` (optional, >= 0) | budget, total spent, remaining; with `proposedAmount` also `can_afford` / `exceeds_budget_by` |

- Each tool has a Pydantic schema (empty schema for tools without input).
- `get_budget_status` has an optional `proposedAmount` so questions like "can I spend 8000 more?" are calculated in Python, not by the LLM.
- The starter data list is never modified.
- Every tool call is printed in the terminal with its input and result.

## Reference values (checked)

| Category | INR |
| --- | ---: |
| Food | 2,200 |
| Travel | 1,800 |
| Shopping | 5,500 |
| Entertainment | 2,200 |
| Utilities | 1,800 |
| **Total** | **13,500** |
| **Remaining** | **6,500** |

## Test requests

```bash
# 1. total -> INR 13,500
curl -X POST localhost:8005/expenses/chat -H "Content-Type: application/json" -d '{"prompt":"How much have I spent?"}'

# 2. food -> INR 2,200
curl -X POST localhost:8005/expenses/chat -H "Content-Type: application/json" -d '{"prompt":"How much did I spend on food?"}'

# 3. highest category -> shopping
curl -X POST localhost:8005/expenses/chat -H "Content-Type: application/json" -d '{"prompt":"Which category is highest?"}'

# 4. remaining -> INR 6,500
curl -X POST localhost:8005/expenses/chat -H "Content-Type: application/json" -d '{"prompt":"How much budget remains?"}'

# 5. proposed purchase -> exceeds by INR 1,500
curl -X POST localhost:8005/expenses/chat -H "Content-Type: application/json" -d '{"prompt":"Can I spend another INR 8,000?"}'

# 6. suggestions from breakdown
curl -X POST localhost:8005/expenses/chat -H "Content-Type: application/json" -d '{"prompt":"How can I reduce expenses?"}'

# 7. unknown category -> no recorded expenses
curl -X POST localhost:8005/expenses/chat -H "Content-Type: application/json" -d '{"prompt":"How much did I spend on rent?"}'

# 8. combined question -> multiple tools
curl -X POST localhost:8005/expenses/chat -H "Content-Type: application/json" -d '{"prompt":"Where am I spending the most money and how much budget is left?"}'

# 9. empty prompt -> 400
curl -X POST localhost:8005/expenses/chat -H "Content-Type: application/json" -d '{"prompt":"  "}'
```

## Screenshots

Screenshots of the server and every test request above are in the [screenshots](screenshots) folder.
