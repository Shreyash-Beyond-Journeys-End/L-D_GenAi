# Assignment 03 - AI Career Research Assistant

Researches current job requirements for a target role using **Tavily search**, compares them with the student's skills and gives a learning roadmap. Built with a LangChain agent (`create_agent`) + Gemini + **FastAPI**.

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

Server runs on `http://localhost:8003` (change with `PORT` in .env).
Interactive docs (Swagger) at `http://localhost:8003/docs`.

## Endpoint

`POST /career/analyze`

```json
{
  "targetRole": "Backend Developer",
  "currentSkills": ["JavaScript", "Node.js", "Express", "MongoDB"],
  "experienceLevel": "Fresher",
  "location": "India",
  "weeksAvailable": 4
}
```

- `currentSkills` must be an array of strings (empty array `[]` is allowed = beginner).
- `weeksAvailable` is optional (bonus), whole number 1-52, default 4.

Response is `{ "response": "..." }` with these sections:
1. Current market requirements (from search)
2. Existing strengths
3. Skill gaps and priorities
4. Learning roadmap
5. Project recommendations
6. Sources (URLs from the search results)

## Status codes

| Code | When |
| --- | --- |
| 200 | `{"response": "..."}` |
| 400 | Missing / empty / wrong type fields (`{"error": "..."}`) |
| 502 | Gemini or Tavily call failed or returned empty text |

## How it works

- The agent has one tool: `TavilySearch` (max 5 results).
- The system prompt tells the agent to search before making any market claims, use only URLs that came from search, and say clearly if evidence is limited or search failed.
- The tool calls are printed in the terminal (`Tool called: tavily_search {...}`) so we can verify the search really happened.
- Only the final AI message text is returned, not the tool messages.

## Test requests

```bash
# 1. backend role
curl -X POST localhost:8003/career/analyze -H "Content-Type: application/json" \
  -d '{"targetRole":"Backend Developer","currentSkills":["JavaScript","Node.js","Express","MongoDB"],"experienceLevel":"Fresher","location":"India"}'

# 2. frontend role
curl -X POST localhost:8003/career/analyze -H "Content-Type: application/json" \
  -d '{"targetRole":"Frontend Developer","currentSkills":["HTML","CSS","React"],"experienceLevel":"Fresher","location":"Bangalore"}'

# 3. AI engineer with no AI skills
curl -X POST localhost:8003/career/analyze -H "Content-Type: application/json" \
  -d '{"targetRole":"AI Engineer","currentSkills":["Python"],"experienceLevel":"Fresher","location":"India"}'

# 4. different location
curl -X POST localhost:8003/career/analyze -H "Content-Type: application/json" \
  -d '{"targetRole":"Backend Developer","currentSkills":["Java"],"experienceLevel":"1 year","location":"Germany"}'

# 5. empty skills + 8 weeks (bonus)
curl -X POST localhost:8003/career/analyze -H "Content-Type: application/json" \
  -d '{"targetRole":"Data Analyst","currentSkills":[],"experienceLevel":"Fresher","location":"India","weeksAvailable":8}'

# 6. missing target role -> 400
curl -X POST localhost:8003/career/analyze -H "Content-Type: application/json" \
  -d '{"currentSkills":["React"],"experienceLevel":"Fresher","location":"India"}'

# 7. currentSkills not an array -> 400
curl -X POST localhost:8003/career/analyze -H "Content-Type: application/json" \
  -d '{"targetRole":"Backend Developer","currentSkills":"Node.js","experienceLevel":"Fresher","location":"India"}'
```

Search failure can be tested by putting a wrong `TAVILY_API_KEY` in `.env` - the API returns 502 or the answer says evidence is not available.

## Screenshots

Screenshots of the server and every test request above are in the [screenshots](screenshots) folder.
