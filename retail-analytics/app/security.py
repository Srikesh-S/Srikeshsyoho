import hashlib
import hmac
import secrets

from fastapi import Header, HTTPException

from app.config import get_settings


def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """401 = no key supplied, 403 = key supplied but wrong."""
    if x_api_key is None:
        raise HTTPException(status_code=401, detail="Missing X-API-Key header")
    expected = get_settings().api_key
    # compare_digest = constant-time comparison (prevents timing attacks)
    if not expected or not secrets.compare_digest(x_api_key.encode(), expected.encode()):
        raise HTTPException(status_code=403, detail="Invalid API key")


def sign_payload(body: bytes, secret: str) -> str:
    """HMAC-SHA256 signature in the form 'sha256=<hex>' (used by the sender and by tests)."""
    digest = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def verify_signature(body: bytes, signature: str | None, secret: str) -> bool:
    if not signature or not secret:
        return False
    expected = sign_payload(body, secret)
    return hmac.compare_digest(expected.encode(), signature.encode())
