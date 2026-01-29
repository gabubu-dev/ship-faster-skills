# demo-api

Generated with Ship-Faster using the `api` skill.

## Quick Start

```bash
# Navigate to project
cd demo-api

# Install dependencies
pip install -e .

# Run with auto-reload
python app/main.py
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
demo-api/
├── app/                    # Application code
│   ├── main.py            # FastAPI entry point
│   ├── routes/            # API endpoints
│   ├── models/            # Database models
│   ├── schemas/           # Pydantic schemas
│   └── core/              # Config & security
├── tests/                 # Test files
├── Dockerfile             # Container definition
├── docker-compose.yml     # Local development
├── pyproject.toml         # Python dependencies
└── deploy/                # Deployment configs
```

## Environment Variables

Copy `.env.example` to `.env` and fill in your values.

## Development

```bash
# Run tests
pytest

# Format code
black app/
```

---

Built with [Ship-Faster](https://github.com/clawdotbot/ship-faster) 🚀