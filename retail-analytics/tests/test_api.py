"""Integration tests: real HTTP calls through FastAPI against a real PostgreSQL test database."""
import json

from app.security import sign_payload

WEBHOOK_URL = "/webhooks/order-events"
SECRET = "test-webhook-secret"


# ---------- success ----------
def test_create_and_get_customer_success(client, auth, customer_payload):
    created = client.post("/customers", json=customer_payload, headers=auth)
    assert created.status_code == 201
    body = created.json()
    assert body["name"] == "Arun" and body["id"] > 0

    fetched = client.get(f"/customers/{body['id']}", headers=auth)
    assert fetched.status_code == 200
    assert fetched.json()["email"] == "arun@example.com"


def test_list_customers_pagination(client, auth):
    for i in range(7):
        r = client.post(
            "/customers",
            json={"name": f"C{i}", "city": "Chennai", "email": f"c{i}@example.com"},
            headers=auth,
        )
        assert r.status_code == 201

    page1 = client.get("/customers?page=1&per_page=5", headers=auth)
    assert page1.status_code == 200
    data = page1.json()
    assert len(data["items"]) == 5 and data["total"] == 7 and data["pages"] == 2

    page2 = client.get("/customers?page=2&per_page=5", headers=auth).json()
    assert len(page2["items"]) == 2


def test_update_and_delete_customer(client, auth, customer_payload):
    cid = client.post("/customers", json=customer_payload, headers=auth).json()["id"]

    updated = client.put(f"/customers/{cid}", json={**customer_payload, "city": "Mumbai"}, headers=auth)
    assert updated.status_code == 200 and updated.json()["city"] == "Mumbai"

    assert client.delete(f"/customers/{cid}", headers=auth).status_code == 204
    assert client.get(f"/customers/{cid}", headers=auth).status_code == 404


# ---------- 401 / 403 ----------
def test_missing_api_key_returns_401(client):
    assert client.get("/customers").status_code == 401


def test_wrong_api_key_returns_403(client):
    assert client.get("/customers", headers={"X-API-Key": "wrong"}).status_code == 403


# ---------- 404 / 409 / 422 ----------
def test_unknown_customer_returns_404(client, auth):
    assert client.get("/customers/99999", headers=auth).status_code == 404


def test_duplicate_email_returns_409(client, auth, customer_payload):
    assert client.post("/customers", json=customer_payload, headers=auth).status_code == 201
    dup = client.post("/customers", json=customer_payload, headers=auth)
    assert dup.status_code == 409


def test_invalid_payload_returns_422(client, auth):
    bad = {"name": "", "city": "Chennai", "email": "not-an-email"}
    assert client.post("/customers", json=bad, headers=auth).status_code == 422


# ---------- webhook ----------
def test_webhook_valid_signature_returns_200(client):
    body = json.dumps({"order_id": 1, "amount": 700}).encode()
    r = client.post(
        WEBHOOK_URL, content=body,
        headers={"X-Signature": sign_payload(body, SECRET), "Content-Type": "application/json"},
    )
    assert r.status_code == 200
    assert r.json() == {"status": "received"}


def test_webhook_tampered_body_returns_401(client):
    original = json.dumps({"order_id": 1, "amount": 700}).encode()
    signature = sign_payload(original, SECRET)
    tampered = json.dumps({"order_id": 1, "amount": 999999}).encode()
    r = client.post(
        WEBHOOK_URL, content=tampered,
        headers={"X-Signature": signature, "Content-Type": "application/json"},
    )
    assert r.status_code == 401


def test_webhook_missing_signature_returns_401(client):
    assert client.post(WEBHOOK_URL, json={"order_id": 1}).status_code == 401
