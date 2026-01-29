"""Main application entry point."""

import os
from fastapi import FastAPI

from app.utils.config import get_settings
from app.adapters.webhook import router as webhook_router

settings = get_settings()

app = FastAPI(
    title="demo-bot",
    description="Async bot/automation service",
    version="1.0.0",
)

@app.get("/")
async def root():
    return {
        "name": "demo-bot",
        "platform": "webhook",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

app.include_router(webhook_router, prefix="/webhook")


from app.tasks.scheduler import start_scheduler

@app.on_event("startup")
async def start_scheduler_event():
    start_scheduler()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.DEBUG,
    )
