"""Command handlers for webhook events."""

import asyncio
from typing import Any, Dict

from app.tasks.queue import enqueue_task


async def handle_webhook_event(payload: Dict[str, Any]):
    """Process webhook events."""
    event_type = payload.get("type", "unknown")
    
    print(f"Processing event: {event_type}")
    
    # Add your event handling logic here
    if event_type == "user.created":
        await handle_user_created(payload)
    elif event_type == "payment.received":
        await handle_payment(payload)
    else:
        print(f"Unknown event type: {event_type}")


async def handle_discord_message(message):
    """Handle Discord messages."""
    content = message.content.lower()
    
    if "hello" in content:
        await message.channel.send(f"Hi {message.author.mention}!")
    elif "help" in content:
        await message.channel.send("Available: !ping, !hello, or just say hello!")


async def handle_slack_event(body, say):
    """Handle Slack events."""
    event = body.get("event", {})
    text = event.get("text", "").lower()
    
    if "status" in text:
        await say("All systems operational! ✅")
    elif "help" in text:
        await say("Try mentioning me with 'status' or 'help'")


async def handle_telegram_message(update, context):
    """Handle Telegram messages."""
    text = update.message.text
    
    await enqueue_task('process_message', {'text': text})
    
    await update.message.reply_text(f"Received: {text}")


async def handle_user_created(payload: Dict[str, Any]):
    """Handle user creation events."""
    user_id = payload.get("user", {}).get("id")
    print(f"New user created: {user_id}")
    # Add your logic here (send welcome email, etc.)


async def handle_payment(payload: Dict[str, Any]):
    """Handle payment events."""
    amount = payload.get("amount")
    print(f"Payment received: ${amount}")
    # Add your logic here (update database, send receipt, etc.)
