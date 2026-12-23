from pathlib import Path
from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from app.config import settings
from app.database import SessionLocal, init_db
from app.schemas import ChatRequest, ChatResponse, EmailDraftRequest, EmailDraftResponse
from app.vector_store import LocalVectorStore
from app.tools import get_customer_by_email, get_order_by_email
from app.llm import generate_text, draft_email_from_history

app = FastAPI(title="Integrated AI Assistant", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
store = LocalVectorStore()
sessions: dict[str, list[dict]] = {}

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/documents")
async def upload_document(file: UploadFile = File(...)):
    allowed = {".txt", ".md", ".csv"}
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in allowed:
        raise HTTPException(status_code=400, detail="Upload a .txt, .md or .csv file.")
    raw = await file.read()
    if len(raw) > 2_000_000:
        raise HTTPException(status_code=413, detail="File is too large. Maximum size is 2 MB.")
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="The file must be UTF-8 text.")
    count = store.add_text(file.filename, content)
    return {"filename": file.filename, "chunks_added": count, "message": "Document indexed successfully."}

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    message = request.message.strip()
    history = sessions.setdefault(request.session_id, [])
    lower = message.lower()
    tools_used = []
    sources = []
    context = ""

    # Demo CRM and order tool routing. The sample records are documented in README.
    if "rahul@example.com" in lower or "priya@example.com" in lower:
        email = "rahul@example.com" if "rahul@example.com" in lower else "priya@example.com"
        if any(word in lower for word in ["customer", "profile", "city", "crm"]):
            customer = get_customer_by_email(db, email)
            tools_used.append("CRM tool")
            answer = f"Customer: {customer}" if customer else "No customer record was found."
        elif any(word in lower for word in ["order", "shipment", "status", "delivery"]):
            orders = get_order_by_email(db, email)
            tools_used.append("Order tool")
            answer = f"Order details: {orders}" if orders else "No orders were found for this email."
        else:
            answer = "Please ask whether you need the customer profile or order status."
    else:
        matches = store.search(message)
        if matches:
            context = "\n\n".join(item["chunk"] for item in matches)
            sources = list(dict.fromkeys(item["source"] for item in matches))
            prompt = f"Answer using only the context. If it does not contain the answer, say you cannot find it.\nContext:\n{context}\nQuestion: {message}"
            answer = generate_text(prompt) or f"Here is the relevant information from the uploaded document:\n{context[:1200]}"
        else:
            answer = "I couldn't find enough information in the uploaded documents to answer that. Please upload a relevant document or ask a question about the sample CRM/order records."
    history.extend([{"role": "user", "content": message}, {"role": "assistant", "content": answer}])
    return ChatResponse(answer=answer, sources=sources, tools_used=tools_used, session_id=request.session_id)

@app.post("/draft-email", response_model=EmailDraftResponse)
def draft_email(request: EmailDraftRequest):
    history = sessions.get(request.session_id, [])
    if not history:
        raise HTTPException(status_code=404, detail="No conversation history found for this session.")
    draft = draft_email_from_history(history, request.tone)
    # Draft only: this endpoint deliberately has no email-sending integration.
    return EmailDraftResponse(**draft, key_points=[m["content"] for m in history if m["role"] == "user"][-3:], next_steps=["Review and edit the draft before using it."])

app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
