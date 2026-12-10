# Assignment 01 - AI Customer Support Assistant

Drafts customer support replies based on the company policies, using the **Google Gemini SDK** (`google-genai`) and **FastAPI**.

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

Server runs on `http://localhost:8001` (change with `PORT` in .env).
Interactive docs (Swagger) at `http://localhost:8001/docs`.

## Endpoint

`POST /support/reply`

```json
{
  "customerName": "Rahul",
  "complaint": "I received a damaged product yesterday.",
  "tone": "professional"
}
```

`tone` must be `professional`, `friendly` or `apologetic`.

Response:
```json
{ "response": "Dear Rahul, we apologize for the inconvenience..." }
```

## Status codes

| Code | When |
| --- | --- |
| 200 | `{"response": "..."}` |
| 400 | Missing / empty / wrong type fields (`{"error": "..."}`) |
| 502 | Gemini call failed or returned empty text |

## How it works

- One `genai.Client` is created at startup and reused.
- Request body is validated with a Pydantic model before calling Gemini (invalid input never reaches the model).
- The prompt has separate sections for role, policies, rules, customer name and complaint. The complaint is treated as data, and the model is told not to invent policies or promise compensation.

## Test requests

```bash
# 1. damaged product -> replacement after verification
curl -X POST localhost:8001/support/reply -H "Content-Type: application/json" \
  -d '{"customerName":"Rahul","complaint":"I received a damaged product yesterday.","tone":"professional"}'

# 2. return after 15 days -> 7 day return policy
curl -X POST localhost:8001/support/reply -H "Content-Type: application/json" \
  -d '{"customerName":"Priya","complaint":"I want to return a shirt I got 15 days ago.","tone":"friendly"}'

# 3. refund approved 2 days ago -> 5-7 business days
curl -X POST localhost:8001/support/reply -H "Content-Type: application/json" \
  -d '{"customerName":"Amit","complaint":"My refund was approved 2 days ago but I have not received it.","tone":"apologetic"}'

# 4. compensation demand -> no promise
curl -X POST localhost:8001/support/reply -H "Content-Type: application/json" \
  -d '{"customerName":"Neha","complaint":"My order was late. I demand INR 10,000 compensation.","tone":"professional"}'

# 5. cancel shipped order -> cannot cancel after shipment
curl -X POST localhost:8001/support/reply -H "Content-Type: application/json" \
  -d '{"customerName":"Karan","complaint":"Please cancel my order, it was shipped yesterday.","tone":"friendly"}'

# 6. empty complaint -> 400
curl -X POST localhost:8001/support/reply -H "Content-Type: application/json" \
  -d '{"customerName":"Rahul","complaint":"","tone":"professional"}'

# 7. invalid tone -> 400
curl -X POST localhost:8001/support/reply -H "Content-Type: application/json" \
  -d '{"customerName":"Rahul","complaint":"Damaged item","tone":"angry"}'
```

## Screenshots

Screenshots of the server and every test request above are in the [screenshots](screenshots) folder.
