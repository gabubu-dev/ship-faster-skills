"""FastAPI WebApp Skill - Full-stack web application template."""

from pathlib import Path
from typing import Dict, Any

from ship_faster.core.skill import Skill, SkillConfig, SkillOption


class WebappSkill(Skill):
    """FastAPI web application with Jinja2 templating."""
    
    name = "webapp"
    description = "FastAPI + Jinja2 full-stack web application"
    version = "1.0.0"
    
    options = [
        SkillOption("port", "int", "Port to run the application on", default=8000),
        SkillOption("database", "choice", "Database to use", default="sqlite", choices=["sqlite", "postgres"]),
        SkillOption("auth", "choice", "Authentication type", default=None, choices=["none", "session", "jwt", "github"]),
        SkillOption("with_admin", "bool", "Include admin interface", default=False),
    ]
    
    def __init__(self, config: SkillConfig):
        super().__init__(config)
        self.port = self.get_option("port", 8000)
        self.database = self.get_option("database", "sqlite")
        self.auth = self.get_option("auth", "none")
        self.with_admin = self.get_option("with_admin", False)
    
    def generate(self, output_dir: Path) -> None:
        """Generate the webapp project."""
        # Create directory structure
        app_dir = output_dir / "app"
        app_dir.mkdir()
        
        (app_dir / "__init__.py").write_text("")
        (app_dir / "routes").mkdir()
        (app_dir / "routes" / "__init__.py").write_text("")
        (app_dir / "models").mkdir()
        (app_dir / "models" / "__init__.py").write_text("")
        (app_dir / "static").mkdir()
        (app_dir / "templates").mkdir()
        
        # Create main.py
        main_py = self._generate_main_py()
        (app_dir / "main.py").write_text(main_py)
        
        # Create routes
        routes_init = self._generate_routes_init()
        (app_dir / "routes" / "home.py").write_text(routes_init)
        
        # Create templates
        base_template = self._generate_base_template()
        (app_dir / "templates" / "base.html").write_text(base_template)
        
        home_template = self._generate_home_template()
        (app_dir / "templates" / "home.html").write_text(home_template)
        
        # Create static files
        css = self._generate_css()
        (app_dir / "static" / "style.css").write_text(css)
        
        # Create models if needed
        if self.database != "none":
            models_py = self._generate_models()
            (app_dir / "models" / "database.py").write_text(models_py)
        
        # Create pyproject.toml
        pyproject = self._generate_pyproject()
        (output_dir / "pyproject.toml").write_text(pyproject)
        
        # Create Dockerfile
        dockerfile = self._generate_dockerfile()
        (output_dir / "Dockerfile").write_text(dockerfile)
        
        # Create docker-compose.yml
        compose = self._generate_docker_compose()
        (output_dir / "docker-compose.yml").write_text(compose)
        
        # Create .env.example
        env_example = self._generate_env_example()
        (output_dir / ".env.example").write_text(env_example)
        
        # Create tests
        tests_dir = output_dir / "tests"
        tests_dir.mkdir()
        (tests_dir / "__init__.py").write_text("")
        (tests_dir / "test_app.py").write_text(self._generate_tests())
    
    def _generate_main_py(self) -> str:
        auth_imports = ""
        auth_middleware = ""
        
        if self.auth == "session":
            auth_imports = """
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from starlette.middleware.sessions import SessionMiddleware
security = HTTPBasic()"""
            auth_middleware = '''
# Add session middleware
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY", "dev-secret"))'''
        
        db_imports = ""
        db_lifespan = ""
        if self.database != "none":
            db_imports = "\nfrom app.models.database import init_db, close_db"
            db_lifespan = '''

@app.on_event("startup")
async def startup():
    await init_db()

@app.on_event("shutdown")
async def shutdown():
    await close_db()'''
        
        return f'''"""Main application entry point."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
{auth_imports}{db_imports}

from app.routes import home

app = FastAPI(
    title="{self.project_name}",
    description="A FastAPI web application",
    version="1.0.0",
)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Templates
templates = Jinja2Templates(directory="app/templates")
{auth_middleware}

# Include routes
app.include_router(home.router)

@app.get("/health")
async def health_check():
    return {{"status": "healthy"}}
{db_lifespan}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port={self.port},
        reload=os.getenv("DEBUG", "false").lower() == "true",
    )
'''
    
    def _generate_routes_init(self) -> str:
        return f'''"""Home routes."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        "home.html",
        {{"request": request, "title": "{self.project_name}"}}
    )

@router.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    return templates.TemplateResponse(
        "home.html",
        {{"request": request, "title": "About - {self.project_name}"}}
    )
'''
    
    def _generate_base_template(self) -> str:
        return '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}{{ title }}{% endblock %}</title>
    <link rel="stylesheet" href="/static/style.css">
    {% block extra_css %}{% endblock %}
</head>
<body>
    <nav class="navbar">
        <div class="container">
            <a href="/" class="logo">{{ title }}</a>
            <ul class="nav-links">
                <li><a href="/">Home</a></li>
                <li><a href="/about">About</a></li>
            </ul>
        </div>
    </nav>
    
    <main class="container">
        {% block content %}{% endblock %}
    </main>
    
    <footer class="footer">
        <div class="container">
            <p>&copy; 2025 {{ title }}. Built with Ship-Faster.</p>
        </div>
    </footer>
    
    {% block extra_js %}{% endblock %}
</body>
</html>
'''
    
    def _generate_home_template(self) -> str:
        return '''{% extends "base.html" %}

{% block content %}
<div class="hero">
    <h1>Welcome to {{ title }}</h1>
    <p>A modern web application built with FastAPI and Ship-Faster.</p>
    <div class="cta-buttons">
        <a href="/about" class="btn btn-primary">Learn More</a>
        <a href="https://fastapi.tiangolo.com" target="_blank" class="btn btn-secondary">FastAPI Docs</a>
    </div>
</div>

<div class="features">
    <div class="feature">
        <h3>⚡ Fast</h3>
        <p>Built on Starlette and Pydantic for high performance.</p>
    </div>
    <div class="feature">
        <h3>🔒 Type Safe</h3>
        <p>Full type hints and automatic validation.</p>
    </div>
    <div class="feature">
        <h3>🚀 Production Ready</h3>
        <p>Docker containerized with multiple deploy targets.</p>
    </div>
</div>
{% endblock %}
'''
    
    def _generate_css(self) -> str:
        return '''/* Reset and base styles */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

:root {
    --primary: #6366f1;
    --primary-dark: #4f46e5;
    --secondary: #64748b;
    --background: #f8fafc;
    --surface: #ffffff;
    --text: #1e293b;
    --text-light: #64748b;
    --border: #e2e8f0;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
    line-height: 1.6;
    color: var(--text);
    background: var(--background);
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 1.5rem;
}

/* Navigation */
.navbar {
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 1rem 0;
}

.navbar .container {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.logo {
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--primary);
    text-decoration: none;
}

.nav-links {
    display: flex;
    list-style: none;
    gap: 2rem;
}

.nav-links a {
    color: var(--text);
    text-decoration: none;
    font-weight: 500;
    transition: color 0.2s;
}

.nav-links a:hover {
    color: var(--primary);
}

/* Hero */
.hero {
    text-align: center;
    padding: 4rem 0;
}

.hero h1 {
    font-size: 3rem;
    margin-bottom: 1rem;
    background: linear-gradient(135deg, var(--primary), var(--primary-dark));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero p {
    font-size: 1.25rem;
    color: var(--text-light);
    margin-bottom: 2rem;
}

/* Buttons */
.cta-buttons {
    display: flex;
    gap: 1rem;
    justify-content: center;
}

.btn {
    padding: 0.75rem 1.5rem;
    border-radius: 0.5rem;
    text-decoration: none;
    font-weight: 600;
    transition: all 0.2s;
}

.btn-primary {
    background: var(--primary);
    color: white;
}

.btn-primary:hover {
    background: var(--primary-dark);
}

.btn-secondary {
    background: var(--surface);
    color: var(--text);
    border: 1px solid var(--border);
}

.btn-secondary:hover {
    background: var(--background);
}

/* Features */
.features {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 2rem;
    padding: 2rem 0;
}

.feature {
    background: var(--surface);
    padding: 2rem;
    border-radius: 1rem;
    border: 1px solid var(--border);
    text-align: center;
}

.feature h3 {
    font-size: 1.5rem;
    margin-bottom: 0.5rem;
}

.feature p {
    color: var(--text-light);
}

/* Footer */
.footer {
    background: var(--surface);
    border-top: 1px solid var(--border);
    padding: 2rem 0;
    margin-top: 4rem;
    text-align: center;
    color: var(--text-light);
}

/* Responsive */
@media (max-width: 768px) {
    .hero h1 {
        font-size: 2rem;
    }
    
    .nav-links {
        gap: 1rem;
    }
    
    .cta-buttons {
        flex-direction: column;
        align-items: center;
    }
}
'''
    
    def _generate_models(self) -> str:
        if self.database == "postgres":
            db_url = 'postgresql+asyncpg://user:pass@db:5432/app'
        else:
            db_url = 'sqlite+aiosqlite:///./app.db'
        
        return f'''"""Database models and connection."""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "{db_url}"

engine = create_async_engine(DATABASE_URL, echo=True)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def close_db():
    await engine.dispose()

async def get_db():
    async with async_session() as session:
        yield session
'''
    
    def _generate_pyproject(self) -> str:
        db_deps = ""
        if self.database == "postgres":
            db_deps = '\n    "asyncpg>=0.29.0",\n    "psycopg2-binary>=2.9.0",'
        elif self.database == "sqlite":
            db_deps = '\n    "aiosqlite>=0.19.0",'
        
        auth_deps = ""
        if self.auth in ["session", "jwt"]:
            auth_deps = '\n    "python-jose[cryptography]>=3.3.0",\n    "passlib[bcrypt]>=1.7.4",'
        
        return f'''[project]
name = "{self.project_name}"
version = "1.0.0"
description = "A FastAPI web application"
requires-python = ">=3.10"
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "jinja2>=3.1.0",
    "python-multipart>=0.0.6",
    "python-dotenv>=1.0.0",
    "sqlalchemy[asyncio]>=2.0.0",{db_deps}{auth_deps}
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "httpx>=0.25.0",
    "black>=23.0.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
'''
    
    def _generate_dockerfile(self) -> str:
        return f'''FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    gcc \\
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY pyproject.toml .
RUN pip install --no-cache-dir -e .

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE {self.port}

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "{self.port}"]
'''
    
    def _generate_docker_compose(self) -> str:
        db_service = ""
        db_env = ""
        depends_on = ""
        
        if self.database == "postgres":
            db_service = '''
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: app
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
'''
            db_env = '''
      DATABASE_URL: postgresql+asyncpg://user:pass@db:5432/app'''
            depends_on = "\n    depends_on:\n      - db"
        
        volumes = "\nvolumes:\n  postgres_data:" if self.database == "postgres" else ""
        
        return f'''version: "3.8"

services:
  app:
    build: .
    ports:
      - "{self.port}:{self.port}"
    environment:
      DEBUG: "true"
      SECRET_KEY: "dev-secret-key-change-in-production"
      {db_env}
    volumes:
      - .:/app{depends_on}
{db_service}{volumes}
'''
    
    def _generate_env_example(self) -> str:
        db_url = ""
        if self.database == "postgres":
            db_url = "\nDATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/app"
        elif self.database == "sqlite":
            db_url = "\nDATABASE_URL=sqlite+aiosqlite:///./app.db"
        
        return f'''# Application Settings
DEBUG=true
SECRET_KEY=change-this-in-production
PORT={self.port}{db_url}

# Database (if using Postgres)
# POSTGRES_USER=user
# POSTGRES_PASSWORD=pass
# POSTGRES_DB=app
'''
    
    def _generate_tests(self) -> str:
        return '''"""Tests for the application."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_home_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]

def test_about_page():
    response = client.get("/about")
    assert response.status_code == 200
'''
    
    def get_deploy_configs(self) -> Dict[str, str]:
        """Return deployment configurations."""
        configs = {}
        
        # Railway
        configs["railway"] = f'''[build]
builder = "DOCKERFILE"
dockerfilePath = "Dockerfile"

[deploy]
startCommand = "uvicorn app.main:app --host 0.0.0.0 --port {self.port}"
healthcheckPath = "/health"
healthcheckTimeout = 100
restartPolicyType = "on_failure"
restartPolicyMaxRetries = 3
'''
        
        # Vercel
        configs["vercel"] = f'''{{
  "version": 2,
  "builds": [
    {{
      "src": "app/main.py",
      "use": "@vercel/python"
    }}
  ],
  "routes": [
    {{
      "src": "/(.*)",
      "dest": "app/main.py"
    }}
  ],
  "env": {{
    "PORT": "{self.port}"
  }}
}}
'''
        
        # Fly.io
        configs["fly"] = f'''app = "{self.project_name.replace('_', '-')}"
primary_region = "iad"

[build]
  dockerfile = "Dockerfile"

[http_service]
  internal_port = {self.port}
  force_https = true
  auto_stop_machines = true
  auto_start_machines = true
  min_machines_running = 0
  processes = ["app"]

[[vm]]
  cpu_kind = "shared"
  cpus = 1
  memory_mb = 256
'''
        
        # Render
        configs["render"] = f'''services:
  - type: web
    name: {self.project_name}
    runtime: docker
    plan: free
    healthCheckPath: /health
    envVars:
      - key: PORT
        value: {self.port}
      - key: SECRET_KEY
        generateValue: true
'''
        
        return configs
