import json
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field, ValidationError

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

class TicketInfo(BaseModel):
    customer_name: str
    product: str
    issue_type: str
    urgency: int = Field(ge=1, le=5)
    summary: str

def extract_ticket(client, model, ticket_text, max_attempts=3):
    feedback = ""
    for attempt in range(1, max_attempts + 1):
        prompt = f"""Extract the support ticket into JSON with exactly these fields:
customer_name (string), product (string), issue_type (string), urgency (integer 1 to 5), summary (string).
Urgency: 1=low, 5=critical. Do not include markdown.
Ticket: {ticket_text}
{feedback}
"""
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0,
                    response_mime_type="application/json",
                    response_schema=TicketInfo,
                ),
            )
            parsed = TicketInfo.model_validate_json(response.text or "")
            print(f"Attempt {attempt}: success")
            return {"success": True, "data": parsed.model_dump(), "attempts": attempt}
        except ValidationError as exc:
            feedback = "Your previous JSON failed validation. Correct these errors and return valid JSON only: " + str(exc)
            print(f"Attempt {attempt}: validation error")
        except Exception as exc:
            feedback = f"Previous response could not be parsed ({type(exc).__name__}: {exc}). Return valid JSON only."
            print(f"Attempt {attempt}: extraction error: {exc}")
    return {"success": False, "error": "Could not extract a valid TicketInfo after 3 attempts.", "attempts": max_attempts}

if __name__ == "__main__":
    if not os.getenv("GEMINI_API_KEY"):
        raise SystemExit("GEMINI_API_KEY missing in .env")
    client = genai.Client()
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    samples = [
        "Customer: Arun. Product: CloudDesk. The monthly fee was charged twice. This blocks finance reconciliation.",
        "Customer: Priya. Product: CloudDesk mobile. App closes every time she opens reports.",
        "Customer: Rahul. Product: SecureLogin. He forgot his password and is locked out.",
        "Customer: Meena. Product: CloudDesk. Invoice PDF is missing from billing history.",
        "Customer: Divya. Product: CloudDesk API. Integration returns timeout errors during sync.",
    ]
    for item in samples:
        print(json.dumps(extract_ticket(client, model, item), indent=2))


