import os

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

# fictional university data (starter data from the assignment)
university_information = [
    {"topic": "attendance", "information": "Students must maintain a minimum attendance of 75%."},
    {"topic": "examination", "information": "End-term examinations begin on December 15."},
    {"topic": "fees", "information": "The semester fee payment deadline is December 5."},
    {"topic": "library", "information": "The library is open from 8 AM to 10 PM."},
    {"topic": "assignments", "information": "Late submissions carry a penalty of 10% per day."},
    {"topic": "scholarship", "information": "Students with a CGPA above 9 are eligible to apply for a merit scholarship."},
]


def find_university_information(topic):
    topic = topic.strip().lower()
    if not topic:
        return {"found": False, "message": "No topic given."}

    for item in university_information:
        # exact match, or things like "exam" -> "examination", "fee" -> "fees"
        if topic == item["topic"] or topic in item["topic"] or item["topic"] in topic:
            return {"found": True, "topic": item["topic"], "information": item["information"]}

    return {"found": False, "message": f"No university information found for topic '{topic}'."}


# tool input schema (pydantic, same idea as zod in JS)
class TopicInput(BaseModel):
    topic: str = Field(
        description="One university topic: attendance, examination, fees, library, assignments or scholarship"
    )


@tool("get_university_information", args_schema=TopicInput)
def get_university_information(topic: str) -> dict:
    """Get the official university policy / information for a single topic.
    Call it once per topic if the question is about more than one topic."""
    print("Tool called: get_university_information, topic =", topic)
    result = find_university_information(topic)
    print("Tool result:", result)
    return result


SYSTEM_PROMPT = """You are a university helpdesk assistant.

Available topics in the university database: attendance, examination, fees, library,
assignments, scholarship.

Rules:
- For any university-specific question, call get_university_information to get the facts.
  Never answer university facts from your own knowledge.
- If a question covers more than one topic, call the tool for each topic.
- If the tool says the information is not found, tell the student the information is
  not available and suggest contacting the university administration. Do not guess.
- Do not invent consequences, penalties or guarantees that are not in the tool result.
  For example, being eligible to apply for a scholarship does not mean it is guaranteed.
- Keep the answer short and clear.
"""

agent = create_agent(model=llm, tools=[get_university_information], system_prompt=SYSTEM_PROMPT)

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


@app.post("/helpdesk/chat")
def helpdesk_chat(body: ChatRequest):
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
    uvicorn.run(app, port=int(os.getenv("PORT", 8004)))
