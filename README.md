# Ship-Faster Skills Collection for Clawdbot

> **Idea → Code → Deploy** in one command

Rapid application deployment skills for Clawdbot. Generate complete, production-ready applications with Docker, deployment configs, and one-command deployment.

## 🚀 Quick Start

```bash
# Install the ship-faster CLI
pip install -e /home/Gabe/gabubu-repos/ship-faster-skills

# Generate and deploy a FastAPI web app
ship create webapp my-api --deploy railway

# Generate a Streamlit dashboard
ship create dashboard data-viz --deploy streamlit-cloud

# Generate a REST API with full CRUD
ship create api todo-service --deploy vercel

# Generate a bot/automation
ship create bot discord-bot --deploy fly
```

## 📦 Available Skills

| Skill | Description | Best For | Deploy Targets |
|-------|-------------|----------|----------------|
| `webapp` | FastAPI + Jinja2 web application | Full-stack web apps | Railway, Fly, Render |
| `dashboard` | Streamlit data dashboard | Data visualization, internal tools | Streamlit Cloud, Railway |
| `api` | Production REST API | Backend services, microservices | Vercel, Railway, Fly |
| `bot` | Automation/bot framework | Discord bots, scheduled jobs, webhooks | Fly, Railway |

## 🛠️ Commands

### `ship create <skill> <name>`

Generate a new project from a skill template.

```bash
ship create webapp my-site --port 8080 --deploy railway
ship create dashboard analytics --with-auth
ship create api payment-service --crud users,orders,payments
ship create bot webhook-handler --schedule "0 */6 * * *"
```

### `ship deploy <target>`

Deploy an existing project.

```bash
# Auto-detect and deploy
ship deploy

# Specific target
ship deploy railway
ship deploy vercel
ship deploy fly
```

### `ship list`

Show available skills and their options.

```bash
ship list
ship list webapp --details
```

## 🎯 Skill Details

### WebApp Skill (FastAPI)

Full-stack web application with:
- FastAPI backend
- Jinja2 templating
- Static file serving
- SQLite/PostgreSQL support
- Docker containerization

```bash
ship create webapp my-blog \
  --database postgres \
  --auth github \
  --deploy railway
```

### Dashboard Skill (Streamlit)

Interactive data dashboard with:
- Streamlit UI
- Pandas/Polars data handling
- Plotly/Matplotlib charts
- Data caching
- secrets.toml config

```bash
ship create dashboard sales-report \
  --data-source bigquery \
  --with-export
```

### API Skill (REST)

Production-ready REST API with:
- FastAPI + Pydantic
- Auto-generated OpenAPI docs
- CRUD endpoints
- JWT authentication
- Rate limiting

```bash
ship create api inventory-api \
  --crud products,warehouses,shipments \
  --auth jwt \
  --rate-limit 100/minute
```

### Bot Skill (Automation)

Bot and automation framework with:
- Async task handling
- Webhook support
- Scheduled jobs
- Queue integration (Redis/Celery)
- Multiple platform adapters

```bash
ship create bot slack-bot \
  --platform slack \
  --schedule "0 9 * * 1-5" \
  --redis
```

## 🔧 Configuration

### Environment Variables

```bash
# Deployment providers
RAILWAY_TOKEN=xxx
VERCEL_TOKEN=xxx
FLY_API_TOKEN=xxx

# Default settings
SHIP_DEFAULT_DEPLOY=railway
SHIP_DEFAULT_REGION=us-east-1
```

### Project Config (`ship.yaml`)

```yaml
name: my-project
skill: webapp
version: 1.0.0

deploy:
  default: railway
  targets:
    railway:
      region: us-east1
      variables:
        - DATABASE_URL
    vercel:
      regions: [iad1, sfo1]
```

## 📁 Project Structure

Generated projects include:

```
my-project/
├── app/                    # Application code
│   ├── __init__.py
│   ├── main.py            # Entry point
│   ├── routes/            # API routes / pages
│   └── models/            # Data models
├── tests/                 # Test suite
├── Dockerfile             # Container definition
├── docker-compose.yml     # Local development
├── pyproject.toml         # Python dependencies
├── requirements.txt       # Alternative deps
├── .env.example           # Environment template
├── ship.yaml              # Ship-faster config
└── deploy/                # Deployment configs
    ├── railway.toml
    ├── vercel.json
    └── fly.toml
```

## 🚢 Deployment Targets

### Railway
```bash
ship deploy railway --env production
```

### Vercel
```bash
ship deploy vercel --prod
```

### Fly.io
```bash
ship deploy fly --region iad
```

### Streamlit Cloud
```bash
ship deploy streamlit
```

### Render
```bash
ship deploy render
```

## 🤖 Clawdbot Integration

Once installed, Clawdbot can use these skills directly:

```
User: "Create a FastAPI app for a todo list and deploy it to Railway"
Clawdbot: Uses ship-faster to generate and deploy
```

## 📝 Development

```bash
# Clone and install
cd /home/Gabe/gabubu-repos/ship-faster-skills
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black ship_faster/
ruff check ship_faster/
```

## 📄 License

MIT - Part of the Clawdbot skills ecosystem.
