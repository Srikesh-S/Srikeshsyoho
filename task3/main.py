import json
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from .tools import init_db, dispatch_tool

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

DECLARATIONS = [
    types.FunctionDeclaration(
        name="get_customer",
        description="Look up customer details and subscription plan by customer ID.",
        parameters={"type": "OBJECT", "properties": {"customer_id": {"type": "INTEGER"}}, "required": ["customer_id"]},
    ),
    types.FunctionDeclaration(
        name="get_order_status",
        description="Look up order status by order ID.",
        parameters={"type": "OBJECT", "properties": {"order_id": {"type": "INTEGER"}}, "required": ["order_id"]},
    ),
]

def ask_with_tools(client, model, question):
    chat = client.chats.create(model=model, config=types.GenerateContentConfig(
        tools=[types.Tool(function_declarations=DECLARATIONS)],
        temperature=0,
    ))
    response = chat.send_message(question)
    for _ in range(5):
        calls = []
        for part in response.candidates[0].content.parts:
            if part.function_call:
                calls.append(part.function_call)
        if not calls:
            return response.text or "I couldn't produce an answer."
        tool_response_parts = []
        for call in calls:
            args = dict(call.args or {})
            print(f"Tool: {call.name}({', '.join(f'{k}={v}' for k,v in args.items())})")
            result = dispatch_tool(call.name, args)
            tool_response_parts.append(types.Part.from_function_response(
                name=call.name, response={"result": result}
            ))
        response = chat.send_message(tool_response_parts)
    return "Stopped after the maximum number of tool-call rounds."

if __name__ == "__main__":
    if not os.getenv("GEMINI_API_KEY"):
        raise SystemExit("GEMINI_API_KEY missing in .env")
    init_db()
    client = genai.Client()
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    q = "Which plan is customer 2 on and where is order 1042?"
    print("Question:", q)
    print("Answer:", ask_with_tools(client, model, q))
    print("\nUnknown-ID safety check:")
    print(json.dumps(dispatch_tool("get_customer", {"customer_id": 999}), indent=2))
    print("\nUnknown-tool safety check:")
    print(json.dumps(dispatch_tool("delete_customer", {"customer_id": 2}), indent=2))


