"""Bot/Automation Skill - Async bots and automation framework."""

from pathlib import Path
from typing import Dict, Any

from ship_faster.core.skill import Skill, SkillConfig, SkillOption


class BotSkill(Skill):
    """Bot and automation framework with webhook support and scheduled jobs."""
    
    name = "bot"
    description = "Async bot/automation with webhooks, scheduled jobs, and queue support"
    version = "1.0.0"
    
    options = [
        SkillOption("platform", "choice", "Bot platform", default="webhook", choices=["webhook", "discord", "slack", "telegram"]),
        SkillOption("schedule", "str", "Cron schedule for jobs (optional)", default=None),
        SkillOption("redis", "bool", "Include Redis for job queues", default=False),
        SkillOption("webhook_secret", "bool", "Enable webhook signature verification", default=True),
    ]
    
    def __init__(self, config: SkillConfig):
        super().__init__(config)
        self.platform = self.get_option("platform", "webhook")
        self.schedule = self.get_option("schedule")
        self.redis = self.get_option("redis", False)
        self.webhook_secret = self.get_option("webhook_secret", True)
    
    def generate(self, output_dir: Path) -> None:
        """Generate the bot project."""
        app_dir = output_dir / "app"
        app_dir.mkdir()
        
        (app_dir / "__init__.py").write_text("")
        
        # Create subdirectories
        for subdir in ["handlers", "tasks", "utils", "adapters"]:
            (app_dir / subdir).mkdir()
            (app_dir / subdir / "__init__.py").write_text("")
        
        # Main entry point
        main_py = self._generate_main()
        (app_dir / "main.py").write_text(main_py)
        
        # Config
        config_py = self._generate_config()
        (app_dir / "utils" / "config.py").write_text(config_py)
        
        # Platform adapter
        adapter_py = self._generate_adapter()
        (app_dir / "adapters" / f"{self.platform}.py").write_text(adapter_py)
        
        # Handlers
        handlers_py = self._generate_handlers()
        (app_dir / "handlers" / "commands.py").write_text(handlers_py)
        
        # Tasks/Scheduler
        if self.schedule:
            scheduler_py = self._generate_scheduler()
            (app_dir / "tasks" / "scheduler.py").write_text(scheduler_py)
            
            jobs_py = self._generate_jobs()
            (app_dir / "tasks" / "jobs.py").write_text(jobs_py)
        
        # Queue (Redis/Celery)
        if self.redis:
            queue_py = self._generate_queue()
            (app_dir / "tasks" / "queue.py").write_text(queue_py)
        
        # Requirements
        requirements = self._generate_requirements()
        (output_dir / "requirements.txt").write_text(requirements)
        
        # Dockerfile
        dockerfile = self._generate_dockerfile()
        (output_dir / "Dockerfile").write_text(dockerfile)
        
        # Docker Compose
        compose = self._generate_docker_compose()
        (output_dir / "docker-compose.yml").write_text(compose)
        
        # .env.example
        env_example = self._generate_env_example()
        (output_dir / ".env.example").write_text(env_example)
        
        # README
        readme = self._generate_readme()
        (output_dir / "README.md").write_text(readme)
    
    def _generate_main(self) -> str:
        imports = ""
        startup_code = ""
        router_code = ""
        
        if self.platform == "webhook":
            imports = "from app.adapters.webhook import router as webhook_router"
            router_code = "app.include_router(webhook_router, prefix=\"/webhook\")"
        elif self.platform == "discord":
            imports = "from app.adapters.discord import start_bot, bot"
            startup_code = '''
@app.on_event("startup")
async def startup():
    import asyncio
    asyncio.create_task(start_bot())
'''
        elif self.platform == "slack":
            imports = "from app.adapters.slack import router as slack_router"
            router_code = "app.include_router(slack_router, prefix=\"/slack\")"
        elif self.platform == "telegram":
            imports = "from app.adapters.telegram import start_bot, application"
            startup_code = '''
@app.on_event("startup")
async def startup():
    import asyncio
    asyncio.create_task(start_bot())
'''
        
        scheduler_code = ""
        if self.schedule:
            scheduler_code = '''
from app.tasks.scheduler import start_scheduler

@app.on_event("startup")
async def start_scheduler_event():
    start_scheduler()
'''
        
        return f'''"""Main application entry point."""

import os
from fastapi import FastAPI

from app.utils.config import get_settings
{imports}

settings = get_settings()

app = FastAPI(
    title="{self.project_name}",
    description="Async bot/automation service",
    version="1.0.0",
)

@app.get("/")
async def root():
    return {{
        "name": "{self.project_name}",
        "platform": "{self.platform}",
        "status": "running"
    }}

@app.get("/health")
async def health_check():
    return {{"status": "healthy"}}

{router_code}
{startup_code}
{scheduler_code}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.DEBUG,
    )
'''
    
    def _generate_config(self) -> str:
        platform_envs = {
            "webhook": 'WEBHOOK_SECRET: str = "change-me"',
            "discord": 'DISCORD_TOKEN: str = ""\n    DISCORD_GUILD_ID: int = 0',
            "slack": 'SLACK_BOT_TOKEN: str = ""\n    SLACK_SIGNING_SECRET: str = ""',
            "telegram": 'TELEGRAM_BOT_TOKEN: str = ""\n    TELEGRAM_WEBHOOK_URL: str = ""',
        }
        
        redis_env = ""
        if self.redis:
            redis_env = '\n    REDIS_URL: str = "redis://localhost:6379/0"'
        
        return f'''"""Application configuration."""

from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    APP_NAME: str = "{self.project_name}"
    DEBUG: bool = False
    PORT: int = 8000
    
    # Platform specific
    {platform_envs.get(self.platform, "")}{redis_env}
    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
'''
    
    def _generate_adapter(self) -> str:
        if self.platform == "webhook":
            return self._generate_webhook_adapter()
        elif self.platform == "discord":
            return self._generate_discord_adapter()
        elif self.platform == "slack":
            return self._generate_slack_adapter()
        elif self.platform == "telegram":
            return self._generate_telegram_adapter()
        return ""
    
    def _generate_webhook_adapter(self) -> str:
        secret_check = ""
        if self.webhook_secret:
            secret_check = '''
    # Verify webhook secret
    auth_header = request.headers.get("X-Webhook-Secret")
    if auth_header != settings.WEBHOOK_SECRET:
        raise HTTPException(status_code=401, detail="Unauthorized")
'''
        
        return f'''"""Webhook adapter for receiving events."""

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
    {secret_check}
    payload = await request.json()
    
    # Process event in background
    background_tasks.add_task(handle_webhook_event, payload)
    
    return {{"status": "accepted", "event_id": payload.get("id")}}


@router.get("/")
async def webhook_info():
    """Webhook endpoint info."""
    auth_info = "X-Webhook-Secret header required" if self.webhook_secret else "none"
    return {{
        "webhook": "{self.project_name}",
        "method": "POST",
        "content_type": "application/json",
        "auth": auth_info,
    }}
'''
    
    def _generate_discord_adapter(self) -> str:
        return '''"""Discord bot adapter."""

import discord
from discord.ext import commands

from app.utils.config import get_settings
from app.handlers.commands import handle_discord_message

settings = get_settings()

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"{bot.user} has connected to Discord!")


@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    
    await handle_discord_message(message)
    await bot.process_commands(message)


@bot.command(name="ping")
async def ping(ctx):
    await ctx.send(f"Pong! Latency: {round(bot.latency * 1000)}ms")


@bot.command(name="hello")
async def hello(ctx):
    await ctx.send(f"Hello {ctx.author.name}!")


async def start_bot():
    await bot.start(settings.DISCORD_TOKEN)
'''
    
    def _generate_slack_adapter(self) -> str:
        return '''"""Slack bot adapter."""

from fastapi import APIRouter, Request, HTTPException
from slack_bolt.adapter.fastapi.async_handler import AsyncSlackRequestHandler
from slack_bolt.async_app import AsyncApp

from app.utils.config import get_settings
from app.handlers.commands import handle_slack_event

settings = get_settings()

app = AsyncApp(
    token=settings.SLACK_BOT_TOKEN,
    signing_secret=settings.SLACK_SIGNING_SECRET,
)


@app.event("app_mention")
async def handle_mention(body, say):
    await handle_slack_event(body, say)


@app.message("hello")
async def message_hello(message, say):
    await say(f"Hey there <@{message['user']}>!")


@app.command("/bot")
async def command_bot(ack, say, command):
    await ack()
    await say(f"Received command: {command['text']}")


handler = AsyncSlackRequestHandler(app)
router = APIRouter()


@router.post("/events")
async def slack_events(request: Request):
    return await handler.handle(request)
'''
    
    def _generate_telegram_adapter(self) -> str:
        return '''"""Telegram bot adapter."""

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from app.utils.config import get_settings
from app.handlers.commands import handle_telegram_message

settings = get_settings()


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hello! I'm your bot.")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Available commands: /start, /help")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await handle_telegram_message(update, context)


# Create application
application = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()

# Add handlers
application.add_handler(CommandHandler("start", start_command))
application.add_handler(CommandHandler("help", help_command))
application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))


async def start_bot():
    await application.initialize()
    await application.start()
    await application.updater.start_polling()
'''
    
    def _generate_handlers(self) -> str:
        return f'''"""Command handlers for {self.platform} events."""

import asyncio
from typing import Any, Dict

{"from app.tasks.queue import enqueue_task" if self.redis else ""}


async def handle_webhook_event(payload: Dict[str, Any]):
    """Process webhook events."""
    event_type = payload.get("type", "unknown")
    
    print(f"Processing event: {{event_type}}")
    
    # Add your event handling logic here
    if event_type == "user.created":
        await handle_user_created(payload)
    elif event_type == "payment.received":
        await handle_payment(payload)
    else:
        print(f"Unknown event type: {{event_type}}")


async def handle_discord_message(message):
    """Handle Discord messages."""
    content = message.content.lower()
    
    if "hello" in content:
        await message.channel.send(f"Hi {{message.author.mention}}!")
    elif "help" in content:
        await message.channel.send("Available: !ping, !hello, or just say hello!")


async def handle_slack_event(body, say):
    """Handle Slack events."""
    event = body.get("event", {{}})
    text = event.get("text", "").lower()
    
    if "status" in text:
        await say("All systems operational! ✅")
    elif "help" in text:
        await say("Try mentioning me with 'status' or 'help'")


async def handle_telegram_message(update, context):
    """Handle Telegram messages."""
    text = update.message.text
    
    {"await enqueue_task('process_message', {'text': text})" if self.redis else "# Process message directly"}
    
    await update.message.reply_text(f"Received: {{text}}")


async def handle_user_created(payload: Dict[str, Any]):
    """Handle user creation events."""
    user_id = payload.get("user", {{}}).get("id")
    print(f"New user created: {{user_id}}")
    # Add your logic here (send welcome email, etc.)


async def handle_payment(payload: Dict[str, Any]):
    """Handle payment events."""
    amount = payload.get("amount")
    print(f"Payment received: ${{amount}}")
    # Add your logic here (update database, send receipt, etc.)
'''
    
    def _generate_scheduler(self) -> str:
        return f'''"""Task scheduler for periodic jobs."""

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.tasks.jobs import scheduled_job

scheduler = AsyncIOScheduler()


def start_scheduler():
    """Start the scheduler with configured jobs."""
    
    # Add scheduled job with cron expression: {self.schedule}
    scheduler.add_job(
        scheduled_job,
        CronTrigger.from_crontab("{self.schedule}"),
        id="main_job",
        replace_existing=True,
    )
    
    scheduler.start()
    print(f"Scheduler started with cron: {self.schedule}")


def stop_scheduler():
    """Stop the scheduler."""
    scheduler.shutdown()
'''
    
    def _generate_jobs(self) -> str:
        return '''"""Scheduled job implementations."""

import asyncio
from datetime import datetime


async def scheduled_job():
    """Main scheduled job - runs according to cron schedule."""
    print(f"Running scheduled job at {datetime.utcnow().isoformat()}")
    
    # Add your periodic tasks here
    await cleanup_old_data()
    await send_summary_report()
    await check_system_health()


async def cleanup_old_data():
    """Clean up old data/temp files."""
    print("Cleaning up old data...")
    # Implementation here


async def send_summary_report():
    """Send daily/periodic summary report."""
    print("Sending summary report...")
    # Implementation here


async def check_system_health():
    """Check system health and alert if issues."""
    print("Checking system health...")
    # Implementation here
'''
    
    def _generate_queue(self) -> str:
        return '''"""Redis task queue implementation."""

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
'''
    
    def _generate_requirements(self) -> str:
        deps = [
            "fastapi>=0.104.0",
            "uvicorn[standard]>=0.24.0",
            "pydantic>=2.0.0",
            "pydantic-settings>=2.0.0",
            "httpx>=0.25.0",
            "python-dotenv>=1.0.0",
        ]
        
        if self.platform == "discord":
            deps.append("discord.py>=2.3.0")
        elif self.platform == "slack":
            deps.append("slack-bolt>=1.18.0")
        elif self.platform == "telegram":
            deps.append("python-telegram-bot>=20.7")
        
        if self.schedule:
            deps.append("apscheduler>=3.10.0")
        
        if self.redis:
            deps.append("redis>=5.0.0")
        
        return "\n".join(deps) + "\n"
    
    def _generate_dockerfile(self) -> str:
        return '''FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY . .

# Create non-root user
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["python", "-m", "app.main"]
'''
    
    def _generate_docker_compose(self) -> str:
        redis_service = ""
        if self.redis:
            redis_service = '''
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
'''
        
        return f'''version: "3.8"

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DEBUG=true
      - PORT=8000
      {"- REDIS_URL=redis://redis:6379/0" if self.redis else ""}
    env_file:
      - .env
    {"depends_on:\n      - redis" if self.redis else ""}
{redis_service}
{"volumes:\n  redis_data:" if self.redis else ""}
'''
    
    def _generate_env_example(self) -> str:
        lines = [
            "# Application",
            "DEBUG=true",
            "PORT=8000",
            "",
        ]
        
        if self.platform == "webhook":
            lines.extend(["# Webhook", "WEBHOOK_SECRET=your-webhook-secret", ""])
        elif self.platform == "discord":
            lines.extend(["# Discord", "DISCORD_TOKEN=your-bot-token", "DISCORD_GUILD_ID=0", ""])
        elif self.platform == "slack":
            lines.extend(["# Slack", "SLACK_BOT_TOKEN=xoxb-your-token", "SLACK_SIGNING_SECRET=your-secret", ""])
        elif self.platform == "telegram":
            lines.extend(["# Telegram", "TELEGRAM_BOT_TOKEN=your-bot-token", "TELEGRAM_WEBHOOK_URL=https://your-domain.com/webhook", ""])
        
        if self.redis:
            lines.extend(["# Redis", "REDIS_URL=redis://localhost:6379/0", ""])
        
        return "\n".join(lines)
    
    def _generate_readme(self) -> str:
        platform_specific = {
            "webhook": "Send POST requests to `/webhook` with your events.",
            "discord": "Invite your bot to a server and use `!ping` or `!hello`.",
            "slack": "Mention the bot or use `/bot` command in Slack.",
            "telegram": "Message your bot on Telegram with any text.",
        }
        
        scheduler_section = ""
        if self.schedule:
            scheduler_section = f'''## Scheduled Jobs

This bot runs scheduled jobs with the cron expression: `{self.schedule}`

Edit `app/tasks/jobs.py` to customize the scheduled tasks.

'''
        
        return f'''# {self.project_name}

A {self.platform} bot/automation service generated with Ship-Faster.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your credentials

# Run locally
python -m app.main
```

## Usage

{platform_specific.get(self.platform, "Configure and run the bot.")}

{scheduler_section}## Deploy

### Railway
```bash
ship deploy railway
```

### Fly.io
```bash
ship deploy fly
```

### Docker
```bash
docker-compose up -d
```

## Project Structure

```
app/
├── main.py              # FastAPI entry point
├── adapters/            # Platform-specific adapters
│   └── {self.platform}.py
├── handlers/            # Event/command handlers
│   └── commands.py
├── tasks/               # Scheduled jobs & queues
│   {"├── scheduler.py" if self.schedule else "#"}
│   {"├── jobs.py" if self.schedule else "#"}
│   └── queue.py
└── utils/               # Utilities & config
    └── config.py
```

## Configuration

All configuration is done via environment variables (see `.env.example`).

### Platform-Specific Setup

{"" if self.platform == "webhook" else f"**{self.platform.capitalize()}:**"}
{"" if self.platform == "webhook" else "1. Create a bot/app in the platform's developer portal"}
{"" if self.platform == "webhook" else "2. Copy the token/credentials to .env"}
{"" if self.platform == "webhook" else "3. Configure webhook URL (if applicable)"}
'''
    
    def get_deploy_configs(self) -> Dict[str, str]:
        configs = {}
        
        # Railway
        configs["railway"] = '''[build]
builder = "DOCKERFILE"

[deploy]
startCommand = "python -m app.main"
healthcheckPath = "/health"
restartPolicyType = "on_failure"
restartPolicyMaxRetries = 10
'''
        
        # Fly.io
        configs["fly"] = f'''app = "{self.project_name.replace('_', '-')}"
primary_region = "iad"

[build]
  dockerfile = "Dockerfile"

[http_service]
  internal_port = 8000
  force_https = true
  auto_stop_machines = false
  auto_start_machines = true
  min_machines_running = 1

[[vm]]
  cpu_kind = "shared"
  cpus = 1
  memory_mb = 256
'''
        
        return configs
