# demo-webapp

Generated with Ship-Faster using the `webapp` skill.

## Quick Start

```bash
# Navigate to project
cd demo-webapp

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
demo-webapp/
├── app/                    # Application code
│   ├── main.py            # FastAPI entry point
│   ├── routes/            # Page routes
│   ├── models/            # Database models
│   ├── templates/         # Jinja2 templates
│   └── static/            # CSS/JS assets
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