# Assignment 04 - AI University Helpdesk Agent

Answers student questions about university policies. The facts come from a **custom tool** (`get_university_information`) that looks up the starter data, not from the model's own knowledge. Built with LangChain `create_agent` + Gemini + **FastAPI**.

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

Server runs on `http://localhost:8004` (change with `PORT` in .env).
Interactive docs (Swagger) at `http://localhost:8004/docs`.

## Endpoint

`POST /helpdesk/chat`

```json
{ "prompt": "What happens if my attendance is 70%?" }
```

Response:
```json
{ "response": "The university requires at least 75% attendance. Your attendance of 70% is below this..." }
```

## Status codes

| Code | When |
| --- | --- |
| 200 | `{"response": "..."}` |
| 400 | Missing / empty / wrong type fields (`{"error": "..."}`) |
| 502 | Gemini call failed or returned empty text |

## Custom tool

| Name | Input | Output |
| --- | --- | --- |
| `get_university_information` | `topic: str` (Pydantic schema) | `{found: true, topic, information}` or `{found: false, message}` |

- `find_university_information()` is a normal Python function: lowercases + strips the topic and matches it (also partial match, e.g. `exam` -> `examination`, `fee` -> `fees`).
- It is wrapped with LangChain's `@tool` decorator and a Pydantic `args_schema` (Python version of Zod).
- Each tool call is printed in the terminal, e.g. `Tool called: get_university_information, topic = fees`.
- Policies are NOT put in the system prompt, only the list of topic names, so the agent has to call the tool.
- No Tavily is used.

## Test requests

```bash
# 1. library hours -> yes, open till 10 PM
curl -X POST localhost:8004/helpdesk/chat -H "Content-Type: application/json" -d '{"prompt":"Can I enter the library at 9 PM?"}'

# 2. fees -> December 5
curl -X POST localhost:8004/helpdesk/chat -H "Content-Type: application/json" -d '{"prompt":"When must I pay fees?"}'

# 3. attendance -> below 75%
curl -X POST localhost:8004/helpdesk/chat -H "Content-Type: application/json" -d '{"prompt":"Is 70% attendance enough?"}'

# 4. two topics -> tool called twice
curl -X POST localhost:8004/helpdesk/chat -H "Content-Type: application/json" -d '{"prompt":"When are exams and when are fees due?"}'

# 5. missing info -> not available
curl -X POST localhost:8004/helpdesk/chat -H "Content-Type: application/json" -d '{"prompt":"What is the hostel Wi-Fi password?"}'

# 6. scholarship -> eligible to apply, not guaranteed
curl -X POST localhost:8004/helpdesk/chat -H "Content-Type: application/json" -d '{"prompt":"Am I guaranteed a scholarship with 9.2 CGPA?"}'

# 7. empty prompt -> 400
curl -X POST localhost:8004/helpdesk/chat -H "Content-Type: application/json" -d '{"prompt":""}'
```

## Screenshots

Screenshots of the server and every test request above are in the [screenshots](screenshots) folder.
