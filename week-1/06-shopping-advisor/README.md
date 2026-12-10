# Assignment 06 - AI Shopping Advisor and Market Comparison Agent

Shopping assistant that uses 3 custom tools for the store catalogue and **Tavily** for online price research. Built with LangChain `create_agent` + Gemini + **FastAPI**.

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
- `TAVILY_API_KEY` - Tavily API key

## Run

```bash
python app.py
```

Server runs on `http://localhost:8006` (change with `PORT` in .env).
Interactive docs (Swagger) at `http://localhost:8006/docs`.

## Endpoint

`POST /shopping/chat`

```json
{ "prompt": "I am a software engineering student looking for a laptop within 60000 with at least 16GB RAM. What should I buy from your store?" }
```

Response:
```json
{ "response": "The ASUS Vivobook costs INR 55,000, has 16GB RAM and is in stock. The Dell Inspiron also matches but is out of stock." }
```

## Status codes

| Code | When |
| --- | --- |
| 200 | `{"response": "..."}` |
| 400 | Missing / empty / wrong type fields (`{"error": "..."}`) |
| 502 | Gemini or Tavily call failed or returned empty text |

## Tools

| Tool | Type | Input | What it does |
| --- | --- | --- | --- |
| `search_product` | custom | `productName: str` | finds a store product (exact or partial name match) |
| `filter_products` | custom | `category: str`, `maxPrice` (optional, inclusive), `minRamGB` (optional) | filters the catalogue, returns stock + `in_stock` |
| `check_stock` | custom | `productName: str` | stock / availability |
| `tavily_search` | external | query | online prices and specs |

- Filtering (category, price <= max, RAM) is done in Python. RAM like `"16GB"` is converted to the number 16. Accessories have no RAM, so they are excluded when a RAM filter is given.
- Out-of-stock products are still returned by the filter (marked `in_stock: false`), and the agent is told never to recommend them as available.
- The system prompt says which source to use for which claim: store facts from custom tools, online prices from Tavily (only when asked to compare / research), general questions answered directly.
- Store prices and online prices are labelled separately, with source links from the search, and a note when the online model may not be the exact same configuration.
- Tool calls are printed in the terminal.

## Test requests

```bash
# 1. internal lookup -> INR 90,000
curl -X POST localhost:8006/shopping/chat -H "Content-Type: application/json" -d '{"prompt":"What is the price of MacBook Air?"}'

# 2. laptops <= 60000 -> Lenovo, ASUS, Dell (Dell out of stock)
curl -X POST localhost:8006/shopping/chat -H "Content-Type: application/json" -d '{"prompt":"Which laptops do you have under or equal to INR 60,000?"}'

# 3. stock -> out of stock
curl -X POST localhost:8006/shopping/chat -H "Content-Type: application/json" -d '{"prompt":"Is Dell Inspiron available?"}'

# 4. recommendation -> ASUS Vivobook
curl -X POST localhost:8006/shopping/chat -H "Content-Type: application/json" -d '{"prompt":"Recommend an available 16GB laptop within INR 60,000"}'

# 5. comparison -> store tool + Tavily
curl -X POST localhost:8006/shopping/chat -H "Content-Type: application/json" -d '{"prompt":"Compare the ASUS Vivobook price in your store with online prices"}'

# 6. laptop + accessories in budget
curl -X POST localhost:8006/shopping/chat -H "Content-Type: application/json" -d '{"prompt":"I need a laptop, a mouse and a keyboard within INR 60,000 total. What can I buy?"}'

# 7. general question -> direct answer, no tools
curl -X POST localhost:8006/shopping/chat -H "Content-Type: application/json" -d '{"prompt":"What is an operating system?"}'

# 8. empty prompt -> 400
curl -X POST localhost:8006/shopping/chat -H "Content-Type: application/json" -d '{"prompt":""}'
```

## Screenshots

Screenshots of the server and every test request above are in the [screenshots](screenshots) folder.
