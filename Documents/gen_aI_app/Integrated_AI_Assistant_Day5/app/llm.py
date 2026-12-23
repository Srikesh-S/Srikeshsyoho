from app.config import settings

def generate_text(prompt: str) -> str:
    """Use Gemini when configured; otherwise return a transparent local demo answer."""
    if settings.gemini_api_key:
        from google import genai
        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
        )
        return (response.text or "").strip()
    return ""

def draft_email_from_history(history: list[dict], tone: str) -> dict:
    conversation = "\n".join(f'{m["role"]}: {m["content"]}' for m in history)
    prompt = f"""
Create a polite email draft based only on this conversation.
Return JSON with exactly: subject, body.
Tone: {tone}. Never claim an email was sent.
Include a greeting, concise summary, key points and next steps where supported.
Conversation:
{conversation}
"""
    text = generate_text(prompt)
    if text:
        import json
        try:
            from app.schemas import EmailDraft
            parsed = json.loads(text)
            validated = EmailDraft.model_validate(parsed)
            return validated.model_dump()
        except Exception:
            pass
    # Safe deterministic fallback for local demo/testing.
    points = [m["content"] for m in history if m["role"] == "user"][-3:]
    greeting = "Hello," if tone == "friendly" else "Dear Team,"
    subject = "Summary of our conversation"
    body = greeting + "\n\nThank you for the conversation. Here is a summary of the points discussed:\n"
    body += "".join(f"- {point}\n" for point in points)
    body += "\nNext step: Please review the points above and let me know if anything needs to be updated.\n\nRegards,"
    return {"subject": subject, "body": body}
