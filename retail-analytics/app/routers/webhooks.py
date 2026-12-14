import json
import logging

from fastapi import APIRouter, BackgroundTasks, Header, HTTPException, Request

from app.config import get_settings
from app.security import verify_signature

logger = logging.getLogger("webhooks")
router = APIRouter(tags=["webhooks"])


def process_event(event: dict) -> None:
    """Slow work happens here, AFTER the 200 response has already been sent."""
    logger.info("Processing order event: %s", event)


@router.post("/webhooks/order-events")
async def order_events(
    request: Request,
    background_tasks: BackgroundTasks,
    x_signature: str | None = Header(default=None),
):
    # The signature is computed over the RAW bytes, so read the raw body (not parsed JSON).
    body = await request.body()
    if not verify_signature(body, x_signature, get_settings().webhook_secret):
        raise HTTPException(status_code=401, detail="Invalid signature")

    try:
        event = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Body is not valid JSON")

    background_tasks.add_task(process_event, event)   # do the real work after responding
    return {"status": "received"}                      # 200 immediately
