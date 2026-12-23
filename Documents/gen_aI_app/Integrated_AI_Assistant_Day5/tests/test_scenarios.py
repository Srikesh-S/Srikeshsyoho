import time
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
SESSION = "scenario-session"

def test_ten_scenarios():
    # Upload one sample document; document questions are answered from its text.
    sample = ("Return policy: Customers can return unused items within 30 days.\n\n"
              "Support hours: Monday to Friday, 9 AM to 6 PM.\n\n"
              "Warranty: Electronics include a one-year limited warranty.")
    upload = client.post("/documents", files={"file":("policy.txt",sample,"text/plain")})
    assert upload.status_code == 200

    scenarios = [
        ("Document 1", "What is the return policy?", True),
        ("Document 2", "What are the support hours?", True),
        ("Document 3", "How long is the electronics warranty?", True),
        ("Unanswerable 1", "What is the CEO's birthday?", True),
        ("Unanswerable 2", "What is the office Wi-Fi password?", True),
        ("CRM 1", "Show customer profile for rahul@example.com", True),
        ("CRM 2", "Show customer profile for priya@example.com", True),
        ("Order 1", "Show order status for rahul@example.com", True),
        ("Order 2", "Show order status for priya@example.com", True),
        ("Email draft", "Please summarize my order issue and next steps.", True),
    ]
    rows = []
    for label, question, expected in scenarios:
        start = time.perf_counter()
        response = client.post("/chat", json={"session_id":SESSION,"message":question})
        elapsed = round((time.perf_counter()-start)*1000, 2)
        passed = response.status_code == 200 and bool(response.json().get("answer"))
        tools = response.json().get("tools_used", []) if response.status_code == 200 else []
        rows.append((label, passed, elapsed, tools))
        assert passed == expected, f"{label} failed"
    draft = client.post("/draft-email", json={"session_id":SESSION,"tone":"formal"})
    assert draft.status_code == 200
    # Print a reproducible result table into the pytest output.
    print("\nScenario | Result | Response ms | Tools")
    for row in rows:
        print(f"{row[0]} | {'PASS' if row[1] else 'FAIL'} | {row[2]} | {', '.join(row[3]) or 'Document/local'}")
