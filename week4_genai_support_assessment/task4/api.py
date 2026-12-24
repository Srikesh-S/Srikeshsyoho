import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from task1.main import classify
from task3.tools import dispatch_tool, init_db
from task4.rag import retrieve, grounded_answer, search_manual_tool

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
app = FastAPI(title="Mini Support Assistant", version="1.0.0")

class AskRequest(BaseModel):
    question: str = Field(min_length=1)

class TicketRequest(BaseModel):
    ticket: str = Field(min_length=1)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1)

def get_client():
    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not configured.")
    return genai.Client()

def get_model():
    return os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ask")
def ask(request: AskRequest):
    try:
        docs = retrieve(request.question, k=3)
        answer, sources = grounded_answer(get_client(), get_model(), request.question, docs)
        return {"answer": answer, "sources": sources}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc))

@app.post("/classify")
def classify_ticket(request: TicketRequest):
    prompt_file = ROOT / "prompts" / "classifier_v2.txt"
    template = prompt_file.read_text(encoding="utf-8")
    try:
        result = classify(get_client(), get_model(), template, request.ticket)
        if result not in {"Billing", "Technical", "Account"}:
            result = "Account" if "account" in result.lower() else "Technical" if "technical" in result.lower() else "Billing" if "billing" in result.lower() else "Unknown"
        return {"category": result}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc))

CHAT_DECLARATIONS = [
    types.FunctionDeclaration(
        name="get_customer",
        description="Get customer profile and plan by customer ID.",
        parameters={"type": "OBJECT", "properties": {"customer_id": {"type": "INTEGER"}}, "required": ["customer_id"]},
    ),
    types.FunctionDeclaration(
        name="get_order_status",
        description="Get order delivery status by order ID.",
        parameters={"type": "OBJECT", "properties": {"order_id": {"type": "INTEGER"}}, "required": ["order_id"]},
    ),
    types.FunctionDeclaration(
        name="search_manual",
        description="Search the product manual for evidence relevant to a product question. Use this for product how-to questions.",
        parameters={"type": "OBJECT", "properties": {"question": {"type": "STRING"}}, "required": ["question"]},
    ),
]

@app.post("/chat")
def chat(request: ChatRequest):
    try:
        client = get_client()
        model = get_model()
        session = client.chats.create(
            model=model,
            config=types.GenerateContentConfig(
                tools=[types.Tool(function_declarations=CHAT_DECLARATIONS)],
                temperature=0,
                system_instruction=(
                    "You are a support assistant. Use customer/order tools for account/order facts. "
                    "Use search_manual for product manual questions. For manual questions, answer only "
                    "from returned excerpts; if they do not support an answer, say exactly 'I don't know.' "
                    "Never invent customer, order, or product details."
                ),
            ),
        )
        response = session.send_message(request.message)
        tool_log = []
        for _ in range(5):
            calls = [p.function_call for p in response.candidates[0].content.parts if p.function_call]
            if not calls:
                return {"answer": response.text or "", "tool_calls": tool_log}
            parts = []
            for call in calls:
                args = dict(call.args or {})
                if call.name == "search_manual":
                    result = search_manual_tool(args.get("question", ""))
                    # Return only retrieved evidence; model is instructed not to go beyond it.
                elif call.name in {"get_customer", "get_order_status"}:
                    result = dispatch_tool(call.name, args)
                else:
                    result = {"error": "Unknown tool"}
                tool_log.append({"tool": call.name, "arguments": args, "result": result})
                parts.append(types.Part.from_function_response(name=call.name, response={"result": result}))
            response = session.send_message(parts)
        return {"answer": "Stopped after maximum tool-call rounds.", "tool_calls": tool_log}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc))


