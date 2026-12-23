from typing import Literal
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=5000)

class ChatResponse(BaseModel):
    answer: str
    sources: list[str] = []
    tools_used: list[str] = []
    session_id: str

class EmailDraftRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    tone: Literal["formal", "friendly"] = "formal"

class EmailDraft(BaseModel):
    subject: str = Field(min_length=3)
    body: str = Field(min_length=10)

class EmailDraftResponse(BaseModel):
    subject: str
    body: str
    recipient: str | None = None
    key_points: list[str] = []
    next_steps: list[str] = []
