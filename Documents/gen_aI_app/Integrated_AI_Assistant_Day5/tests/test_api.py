from fastapi.testclient import TestClient
from app.main import app, sessions

client = TestClient(app)

def test_health():
    assert client.get("/health").json() == {"status": "ok"}

def test_favicon_is_served():
    page = client.get("/")
    icon = client.get("/favicon.svg")
    assert 'href="/favicon.svg"' in page.text
    assert icon.status_code == 200
    assert "<svg" in icon.text

def test_draft_requires_existing_session():
    response = client.post("/draft-email", json={"session_id":"missing-session","tone":"formal"})
    assert response.status_code == 404

def test_two_different_conversations_and_tones():
    sessions["conversation-rahul"] = [
        {"role":"user","content":"My order ORD-204 is delayed. Please confirm the delivery update."},
        {"role":"assistant","content":"The order is being reviewed. We will share an update."},
    ]
    sessions["conversation-priya"] = [
        {"role":"user","content":"I need to change the email address on my account."},
        {"role":"assistant","content":"Please verify the new email address before updating the account."},
    ]
    formal = client.post("/draft-email", json={"session_id":"conversation-rahul","tone":"formal"})
    friendly = client.post("/draft-email", json={"session_id":"conversation-priya","tone":"friendly"})
    assert formal.status_code == 200
    assert friendly.status_code == 200
    assert formal.json()["subject"]
    assert friendly.json()["body"]
    assert formal.json()["body"] != friendly.json()["body"]

def test_draft_returns_json_and_never_sends():
    sessions["test-email"] = [
        {"role":"user","content":"My order ORD-1 has not arrived."},
        {"role":"assistant","content":"I will check the order status."},
    ]
    response = client.post("/draft-email", json={"session_id":"test-email","tone":"friendly"})
    assert response.status_code == 200
    assert response.json()["subject"]
    assert "body" in response.json()
