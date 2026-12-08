import hashlib
import hmac
from src.config import settings

def signature(body: bytes):
    digest = hmac.new(settings.webhook_secret.encode(), body, hashlib.sha256).hexdigest()
    return "sha256=" + digest

def test_valid_webhook(client):
    body = b'{"event":"customer.created","id":1}'
    response = client.post("/webhooks/customer-events", content=body,
                           headers={"X-Signature": signature(body)})
    assert response.status_code == 200
    assert response.json() == {"status": "accepted"}

def test_tampered_webhook(client):
    signed = b'{"event":"customer.created","id":1}'
    tampered = b'{"event":"customer.deleted","id":1}'
    response = client.post("/webhooks/customer-events", content=tampered,
                           headers={"X-Signature": signature(signed)})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid signature"}

def test_missing_webhook_signature(client):
    assert client.post("/webhooks/customer-events", content=b'{}').status_code == 401
