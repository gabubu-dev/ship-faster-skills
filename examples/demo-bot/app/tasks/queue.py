"""Redis task queue implementation."""

import json
import asyncio
from typing import Any, Dict
import redis.asyncio as redis

from app.utils.config import get_settings

settings = get_settings()
redis_client = None


async def get_redis():
    """Get Redis connection."""
    global redis_client
    if redis_client is None:
        redis_client = redis.from_url(settings.REDIS_URL)
    return redis_client


async def enqueue_task(task_name: str, payload: Dict[str, Any]) -> str:
    """Add a task to the queue."""
    r = await get_redis()
    task = {
        "name": task_name,
        "payload": payload,
        "status": "pending",
    }
    await r.lpush("task_queue", json.dumps(task))
    return f"task_{{await r.llen('task_queue')}}"


async def process_queue():
    """Worker to process queued tasks."""
    r = await get_redis()
    
    while True:
        # Blocking pop from queue
        result = await r.brpop("task_queue", timeout=1)
        if result:
            _, task_data = result
            task = json.loads(task_data)
            await execute_task(task)
        await asyncio.sleep(0.1)


async def execute_task(task: Dict[str, Any]):
    """Execute a queued task."""
    task_name = task["name"]
    payload = task["payload"]
    
    print(f"Executing task: {task_name}")
    
    if task_name == "process_message":
        # Handle message processing
        pass
    elif task_name == "send_notification":
        # Handle notification
        pass
    else:
        print(f"Unknown task: {task_name}")
