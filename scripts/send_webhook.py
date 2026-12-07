"""Send a VALID and a TAMPERED webhook to the running API.
1) uvicorn app.main:app --reload     2) python -m scripts.send_webhook
"""
import json

import httpx

from app.config import get_settings
from app.security import sign_payload

URL = "http://localhost:8000/webhooks/order-events"
secret = get_settings().webhook_secret

body = json.dumps({"order_id": 123, "customer_id": 1, "amount": 700}).encode()
headers = {"Content-Type": "application/json", "X-Signature": sign_payload(body, secret)}

r = httpx.post(URL, content=body, headers=headers)
print("Valid signature    ->", r.status_code, r.json())

tampered = json.dumps({"order_id": 123, "customer_id": 1, "amount": 999999}).encode()
r = httpx.post(URL, content=tampered, headers=headers)   # signature belongs to the ORIGINAL body
print("Tampered body      ->", r.status_code, r.json())
