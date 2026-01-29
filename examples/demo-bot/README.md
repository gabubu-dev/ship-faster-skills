# demo-bot

Generated with Ship-Faster using the `bot` skill.

## Quick Start

```bash
# Navigate to project
cd demo-bot

# Install dependencies
pip install -r requirements.txt

# Run the bot
python -m app.main
```

## Deploy

```bash
# Deploy to Railway
ship deploy railway

# Or deploy to Fly.io
ship deploy fly
```

## Project Structure

```
demo-bot/
├── app/                    # Application code
│   ├── main.py            # Entry point
│   ├── handlers/          # Command handlers
│   ├── adapters/          # Platform adapters
│   └── tasks/             # Scheduled jobs
├── tests/                 # Test files
├── Dockerfile             # Container definition
├── docker-compose.yml     # Local development
├── requirements.txt       # Python dependencies
└── deploy/                # Deployment configs
```

## Environment Variables

Copy `.env.example` to `.env` and fill in your values.

## Development

```bash
# Local development with Docker
docker-compose up
```

---

Built with [Ship-Faster](https://github.com/clawdotbot/ship-faster) 🚀