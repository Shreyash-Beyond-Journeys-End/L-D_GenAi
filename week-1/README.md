# Week 1 Assignments

All assignments are written in **Python** using **FastAPI**, Gemini, LangChain, Tavily and Pydantic.

| # | Assignment | Main concept | Port |
| --- | --- | --- | --- |
| 01 | [AI Customer Support Assistant](01-customer-support) | Gemini SDK | 8001 |
| 02 | [AI Interview Feedback System](02-interview-evaluator) | LangChain `invoke()` | 8002 |
| 03 | [AI Career Research Assistant](03-career-research) | Agent + Tavily | 8003 |
| 04 | [AI University Helpdesk Agent](04-university-helpdesk) | Custom tool | 8004 |
| 05 | [AI Smart Expense Assistant](05-expense-assistant) | Multiple custom tools | 8005 |
| 06 | [AI Shopping Advisor](06-shopping-advisor) | Custom tools + Tavily | 8006 |

Each folder has its own `app.py`, `requirements.txt`, `.env.example`, `.gitignore` and `README.md` with setup steps and test requests.

Common points:
- API keys are read from `.env` (never committed), see `.env.example`.
- Invalid input returns **400**, AI/search failure or empty answer returns **502**, success returns **200** with `{"response": "..."}`.
- For agents only the final AI message text is returned, tool calls are only printed in the terminal.
