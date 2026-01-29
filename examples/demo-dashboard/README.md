# demo-dashboard

Generated with Ship-Faster using the `dashboard` skill.

## Quick Start

```bash
# Navigate to project
cd demo-dashboard

# Install dependencies
pip install -r requirements.txt

# Run locally
streamlit run app/main.py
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
demo-dashboard/
├── app/                    # Application code
│   ├── main.py            # Streamlit entry point
│   ├── pages/             # Dashboard pages
│   └── utils/             # Data utilities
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