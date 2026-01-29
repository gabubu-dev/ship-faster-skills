"""Webhook adapter for receiving events."""

import hmac
import hashlib
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks

from app.utils.config import get_settings
from app.handlers.commands import handle_webhook_event

settings = get_settings()
router = APIRouter()


@router.post("/")
async def webhook(request: Request, background_tasks: BackgroundTasks):
    """Receive webhook events."""
    
    # Verify webhook secret
    auth_header = request.headers.get("X-Webhook-Secret")
    if auth_header != settings.WEBHOOK_SECRET:
        raise HTTPException(status_code=401, detail="Unauthorized")

    payload = await request.json()
    
    # Process event in background
    background_tasks.add_task(handle_webhook_event, payload)
    
    return {"status": "accepted", "event_id": payload.get("id")}


@router.get("/")
async def webhook_info():
    """Webhook endpoint info."""
    auth_info = "X-Webhook-Secret header required" if self.webhook_secret else "none"
    return {
        "webhook": "demo-bot",
        "method": "POST",
        "content_type": "application/json",
        "auth": auth_info,
    }
