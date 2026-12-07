import secrets
from fastapi import Header, HTTPException, status
from src.config import settings

def require_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")):
    if x_api_key is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing API key")
    if not secrets.compare_digest(x_api_key, settings.api_key):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid API key")
    return x_api_key
