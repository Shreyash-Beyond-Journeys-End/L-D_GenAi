import os
from typing import Optional

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field, field_validator

load_dotenv()

if not os.getenv("GEMINI_API_KEY"):
    raise Exception("GEMINI_API_KEY is missing in .env file")

llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
    google_api_key=os.getenv("GEMINI_API_KEY"),
    max_retries=2,
)

# starter data - all amounts in INR, one month
expenses = [
    {"id": 1, "category": "food", "amount": 450},
    {"id": 2, "category": "travel", "amount": 1200},
    {"id": 3, "category": "shopping", "amount": 2500},
    {"id": 4, "category": "food", "amount": 800},
    {"id": 5, "category": "entertainment", "amount": 1500},
    {"id": 6, "category": "travel", "amount": 600},
    {"id": 7, "category": "food", "amount": 950},
    {"id": 8, "category": "shopping", "amount": 3000},
    {"id": 9, "category": "utilities", "amount": 1800},
    {"id": 10, "category": "entertainment", "amount": 700},
]
monthly_budget = 20000


# ---------- normal python functions (all the maths happens here, not in the LLM) ----------

def total_expenses():
    return sum(e["amount"] for e in expenses)


def category_expenses(category):
    category = category.strip().lower()
    matching = [e["amount"] for e in expenses if e["category"] == category]
    if not matching:
        return {"found": False, "category": category, "message": f"No expenses recorded for '{category}'."}
    return {"found": True, "category": category, "total": sum(matching), "currency": "INR"}


def expense_breakdown():
    breakdown = {}
    for e in expenses:
        breakdown[e["category"]] = breakdown.get(e["category"], 0) + e["amount"]
    # sort from highest to lowest so the top category is easy to see
    return dict(sorted(breakdown.items(), key=lambda x: x[1], reverse=True))


def budget_status(proposed_amount=None):
    total = total_expenses()
    remaining = monthly_budget - total
    status = {"budget": monthly_budget, "total_spent": total, "remaining": remaining, "currency": "INR"}

    if proposed_amount is not None:
        after = remaining - proposed_amount
        status["proposed_amount"] = proposed_amount
        status["remaining_after_proposed"] = after
        status["can_afford"] = after >= 0
        if after < 0:
            status["exceeds_budget_by"] = -after
    return status


# ---------- tools ----------

class NoInput(BaseModel):
    pass


class CategoryInput(BaseModel):
    category: str = Field(description="Expense category name, e.g. food, travel, shopping")


class BudgetInput(BaseModel):
    proposedAmount: Optional[float] = Field(
        default=None, ge=0, description="Optional new expense amount in INR to check against the remaining budget"
    )


@tool("get_total_expenses", args_schema=NoInput)
def get_total_expenses() -> dict:
    """Get the total amount spent this month across all categories (INR)."""
    result = {"total_spent": total_expenses(), "currency": "INR"}
    print("Tool called: get_total_expenses ->", result)
    return result


@tool("get_category_expenses", args_schema=CategoryInput)
def get_category_expenses(category: str) -> dict:
    """Get the total amount spent in one specific category (INR)."""
    result = category_expenses(category)
    print("Tool called: get_category_expenses, category =", category, "->", result)
    return result


@tool("get_expense_breakdown", args_schema=NoInput)
def get_expense_breakdown() -> dict:
    """Get spending grouped by category, sorted from highest to lowest (INR).
    Useful to find the highest category or to give saving suggestions."""
    result = expense_breakdown()
    print("Tool called: get_expense_breakdown ->", result)
    return result


@tool("get_budget_status", args_schema=BudgetInput)
def get_budget_status(proposedAmount: Optional[float] = None) -> dict:
    """Get the monthly budget, total spent and remaining balance (INR).
    Pass proposedAmount to check if a new purchase fits in the remaining budget."""
    result = budget_status(proposedAmount)
    print("Tool called: get_budget_status, proposedAmount =", proposedAmount, "->", result)
    return result


SYSTEM_PROMPT = """You are a personal expense assistant. All amounts are in INR for one month.

Rules:
- Always use the tools to get spending numbers. Do not calculate totals yourself and
  do not make up any numbers.
- For questions about whether the user can afford something, call get_budget_status with
  proposedAmount and use the numbers it returns.
- If a category has no recorded expenses, say that there are no recorded expenses for it.
- Saving suggestions must be based on the actual breakdown from the tools. Make it clear
  which parts are numbers from the data and which parts are your suggestions.
- Write amounts like INR 13,500. Keep the answer short.
"""

agent = create_agent(
    model=llm,
    tools=[get_total_expenses, get_category_expenses, get_expense_breakdown, get_budget_status],
    system_prompt=SYSTEM_PROMPT,
)

app = FastAPI()


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):
    return JSONResponse(status_code=400, content={"error": exc.errors()[0]["msg"]})


class ChatRequest(BaseModel):
    prompt: str

    @field_validator("prompt")
    @classmethod
    def not_blank(cls, value):
        if not value.strip():
            raise ValueError("prompt must not be empty")
        return value.strip()


@app.post("/expenses/chat")
def expenses_chat(body: ChatRequest):
    try:
        result = agent.invoke({"messages": [{"role": "user", "content": body.prompt}]})
    except Exception as e:
        print("Agent call failed:", e)
        return JSONResponse(status_code=502, content={"error": "AI service failed"})

    answer = result["messages"][-1].text
    if not answer or not answer.strip():
        return JSONResponse(status_code=502, content={"error": "AI service returned an empty response"})

    return {"response": answer.strip()}


if __name__ == "__main__":
    uvicorn.run(app, port=int(os.getenv("PORT", 8005)))
