import hashlib
import hmac
import os
import requests
from dotenv import load_dotenv

load_dotenv()
secret = os.getenv("WEBHOOK_SECRET", "local-development-webhook-secret")
url = "http://127.0.0.1:8000/webhooks/customer-events"
payload = b'{"event":"customer.created","customer_id":123}'
digest = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
signature = "sha256=" + digest

valid = requests.post(url, data=payload, headers={"X-Signature": signature})
print("Valid:", valid.status_code, valid.text)

tampered = requests.post(url, data=payload + b" ", headers={"X-Signature": signature})
print("Tampered:", tampered.status_code, tampered.text)
