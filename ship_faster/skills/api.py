"""REST API Skill - Production-ready API with FastAPI."""

from pathlib import Path
from typing import Dict, Any, List

from ship_faster.core.skill import Skill, SkillConfig, SkillOption


class ApiSkill(Skill):
    """Production REST API with FastAPI and Pydantic."""
    
    name = "api"
    description = "Production-ready REST API with CRUD, auth, and OpenAPI docs"
    version = "1.0.0"
    
    options = [
        SkillOption("port", "int", "Port to run the API on", default=8000),
        SkillOption("crud", "str", "Comma-separated list of CRUD resources", default="items,users"),
        SkillOption("auth", "choice", "Authentication type", default="jwt", choices=["none", "jwt", "api_key"]),
        SkillOption("rate_limit", "str", "Rate limit (e.g., 100/minute)", default="100/minute"),
        SkillOption("cors", "bool", "Enable CORS", default=True),
        SkillOption("database", "choice", "Database", default="sqlite", choices=["sqlite", "postgres"]),
    ]
    
    def __init__(self, config: SkillConfig):
        super().__init__(config)
        self.port = self.get_option("port", 8000)
        self.crud_resources = self.get_option("crud", "items,users")
        if isinstance(self.crud_resources, str):
            self.crud_resources = [r.strip() for r in self.crud_resources.split(",")]
        self.auth = self.get_option("auth", "jwt")
        self.rate_limit = self.get_option("rate_limit", "100/minute")
        self.cors = self.get_option("cors", True)
        self.database = self.get_option("database", "sqlite")
    
    def generate(self, output_dir: Path) -> None:
        """Generate the API project."""
        app_dir = output_dir / "app"
        app_dir.mkdir()
        
        (app_dir / "__init__.py").write_text("")
        
        # Create subdirectories
        for subdir in ["models", "schemas", "routes", "services", "core", "deps"]:
            (app_dir / subdir).mkdir()
            (app_dir / subdir / "__init__.py").write_text("")
        
        # Core config
        config_py = self._generate_config()
        (app_dir / "core" / "config.py").write_text(config_py)
        
        # Database
        db_py = self._generate_database()
        (app_dir / "core" / "database.py").write_text(db_py)
        
        # Security
        security_py = self._generate_security()
        (app_dir / "core" / "security.py").write_text(security_py)
        
        # Dependencies
        deps_py = self._generate_deps()
        (app_dir / "deps" / "auth.py").write_text(deps_py)
        
        # Models
        base_model = self._generate_base_model()
        (app_dir / "models" / "base.py").write_text(base_model)
        
        # Generate CRUD models and schemas
        for resource in self.crud_resources:
            model_py = self._generate_model(resource)
            (app_dir / "models" / f"{resource}.py").write_text(model_py)
            
            schema_py = self._generate_schema(resource)
            (app_dir / "schemas" / f"{resource}.py").write_text(schema_py)
            
            route_py = self._generate_route(resource)
            (app_dir / "routes" / f"{resource}.py").write_text(route_py)
        
        # Main app
        main_py = self._generate_main()
        (app_dir / "main.py").write_text(main_py)
        
        # Pyproject
        pyproject = self._generate_pyproject()
        (output_dir / "pyproject.toml").write_text(pyproject)
        
        # Dockerfile
        dockerfile = self._generate_dockerfile()
        (output_dir / "Dockerfile").write_text(dockerfile)
        
        # Docker Compose
        compose = self._generate_docker_compose()
        (output_dir / "docker-compose.yml").write_text(compose)
        
        # Tests
        tests_dir = output_dir / "tests"
        tests_dir.mkdir()
        (tests_dir / "__init__.py").write_text("")
        (tests_dir / "test_api.py").write_text(self._generate_tests())
        
        # .env.example
        env_example = self._generate_env_example()
        (output_dir / ".env.example").write_text(env_example)
    
    def _generate_config(self) -> str:
        return f'''"""Application configuration."""

import os
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # App
    APP_NAME: str = "{self.project_name}"
    DEBUG: bool = False
    PORT: int = {self.port}
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"
    
    # Database
    DATABASE_URL: str = "{'postgresql+asyncpg://user:pass@localhost:5432/db' if self.database == 'postgres' else 'sqlite+aiosqlite:///./app.db'}"
    
    # CORS
    CORS_ORIGINS: list = ["*"]
    
    # Rate Limiting
    RATE_LIMIT: str = "{self.rate_limit}"
    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
'''
    
    def _generate_database(self) -> str:
        return '''"""Database configuration."""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool

from app.core.config import get_settings

settings = get_settings()

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    poolclass=NullPool if settings.DEBUG else None,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

Base = declarative_base()


async def get_db():
    """Dependency for getting database sessions."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
'''
    
    def _generate_security(self) -> str:
        if self.auth == "none":
            return '''"""Security utilities (auth disabled)."""

from typing import Optional

def create_access_token(data: dict) -> str:
    return "no-auth"

def verify_token(token: str) -> Optional[dict]:
    return {"sub": "anonymous"}
'''
        
        return '''"""Security utilities."""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import get_settings

settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None
'''
    
    def _generate_deps(self) -> str:
        if self.auth == "none":
            return '''"""Authentication dependencies (disabled)."""

from typing import Optional

async def get_current_user():
    return {"id": 1, "username": "anonymous", "is_active": True}
'''
        
        return '''"""Authentication dependencies."""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.security import verify_token

security = HTTPBearer()


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = verify_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )
    
    # In production, fetch user from database
    return {"id": int(user_id), "username": f"user_{user_id}", "is_active": True}


async def get_current_active_user(current_user = Depends(get_current_user)):
    if not current_user.get("is_active"):
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user
'''
    
    def _generate_base_model(self) -> str:
        return '''"""Base model for all database models."""

from datetime import datetime
from sqlalchemy import Column, Integer, DateTime

from app.core.database import Base


class BaseModel(Base):
    """Base model with common fields."""
    __abstract__ = True
    
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
'''
    
    def _generate_model(self, resource: str) -> str:
        singular = resource.rstrip('s')
        class_name = singular.capitalize()
        
        return f'''"""{class_name} database model."""

from sqlalchemy import Column, String, Text, Boolean, Float, Integer

from app.models.base import BaseModel


class {class_name}(BaseModel):
    """{class_name} model."""
    __tablename__ = "{resource}"
    
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    
    # Add your custom fields here
    # count = Column(Integer, default=0)
    # value = Column(Float, default=0.0)
'''
    
    def _generate_schema(self, resource: str) -> str:
        singular = resource.rstrip('s')
        class_name = singular.capitalize()
        
        return f'''"""{class_name} Pydantic schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class {class_name}Base(BaseModel):
    """Base {class_name} schema."""
    name: str
    description: Optional[str] = None
    is_active: bool = True


class {class_name}Create({class_name}Base):
    """Schema for creating a {class_name}."""
    pass


class {class_name}Update(BaseModel):
    """Schema for updating a {class_name}."""
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class {class_name}InDB({class_name}Base):
    """Schema for {class_name} as stored in DB."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime
    updated_at: datetime


class {class_name}Response({class_name}InDB):
    """Schema for {class_name} API responses."""
    pass
'''
    
    def _generate_route(self, resource: str) -> str:
        singular = resource.rstrip('s')
        class_name = singular.capitalize()
        
        auth_deps = ""
        if self.auth != "none":
            auth_deps = '''
from app.deps.auth import get_current_active_user
'''
        
        auth_param = ""
        if self.auth != "none":
            auth_param = ''',
    current_user: dict = Depends(get_current_active_user)'''
        
        return f'''"""{class_name} API routes."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.core.database import get_db
{auth_deps}
from app.models.{resource} import {class_name}
from app.schemas.{resource} import (
    {class_name}Create,
    {class_name}Update,
    {class_name}Response,
)

router = APIRouter(prefix="/{resource}", tags=["{resource}"])


@router.get("/", response_model=List[{class_name}Response])
async def list_{resource}(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db){auth_param}
):
    """List all {resource}."""
    result = await db.execute(
        select({class_name})
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.post("/", response_model={class_name}Response, status_code=status.HTTP_201_CREATED)
async def create_{singular}(
    item: {class_name}Create,
    db: AsyncSession = Depends(get_db){auth_param}
):
    """Create a new {singular}."""
    db_item = {class_name}(**item.model_dump())
    db.add(db_item)
    await db.flush()
    await db.refresh(db_item)
    return db_item


@router.get("/{{item_id}}", response_model={class_name}Response)
async def get_{singular}(
    item_id: int,
    db: AsyncSession = Depends(get_db){auth_param}
):
    """Get a {singular} by ID."""
    result = await db.execute(
        select({class_name}).where({class_name}.id == item_id)
    )
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="{class_name} not found"
        )
    return item


@router.put("/{{item_id}}", response_model={class_name}Response)
async def update_{singular}(
    item_id: int,
    item_update: {class_name}Update,
    db: AsyncSession = Depends(get_db){auth_param}
):
    """Update a {singular}."""
    result = await db.execute(
        select({class_name}).where({class_name}.id == item_id)
    )
    db_item = result.scalar_one_or_none()
    
    if not db_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="{class_name} not found"
        )
    
    update_data = item_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)
    
    await db.flush()
    await db.refresh(db_item)
    return db_item


@router.delete("/{{item_id}}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_{singular}(
    item_id: int,
    db: AsyncSession = Depends(get_db){auth_param}
):
    """Delete a {singular}."""
    result = await db.execute(
        select({class_name}).where({class_name}.id == item_id)
    )
    db_item = result.scalar_one_or_none()
    
    if not db_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="{class_name} not found"
        )
    
    await db.delete(db_item)
    return None
'''
    
    def _generate_main(self) -> str:
        cors_code = ""
        if self.cors:
            cors_code = '''
from fastapi.middleware.cors import CORSMiddleware

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
'''
        
        route_imports = ""
        route_includes = ""
        for resource in self.crud_resources:
            route_imports += f"from app.routes import {resource}\n"
            route_includes += f'app.include_router({resource}.router)\n'
        
        return f'''"""Main application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.database import engine, Base
{route_imports}

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    description="A production-ready REST API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)
{cors_code}
@app.get("/")
async def root():
    return {{
        "name": settings.APP_NAME,
        "version": "1.0.0",
        "docs": "/docs"
    }}


@app.get("/health")
async def health_check():
    return {{"status": "healthy"}}


# Include routers
{route_includes}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.DEBUG,
    )
'''
    
    def _generate_pyproject(self) -> str:
        db_deps = ""
        if self.database == "postgres":
            db_deps = '\n    "asyncpg>=0.29.0",'
        else:
            db_deps = '\n    "aiosqlite>=0.19.0",'
        
        auth_deps = ""
        if self.auth == "jwt":
            auth_deps = '''
    "python-jose[cryptography]>=3.3.0",
    "passlib[bcrypt]>=1.7.4",'''
        
        return f'''[project]
name = "{self.project_name}"
version = "1.0.0"
description = "A production-ready REST API"
requires-python = ">=3.10"
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "pydantic>=2.0.0",
    "pydantic-settings>=2.0.0",
    "sqlalchemy[asyncio]>=2.0.0",
    "python-multipart>=0.0.6",{db_deps}{auth_deps}
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "httpx>=0.25.0",
    "pytest-asyncio>=0.21.0",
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
RUN apt-get update && apt-get install -y gcc && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY pyproject.toml .
RUN pip install --no-cache-dir -e .

# Copy application
COPY . .

# Create non-root user
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE {self.port}

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "{self.port}"]
'''
    
    def _generate_docker_compose(self) -> str:
        db_service = ""
        if self.database == "postgres":
            db_service = '''
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: api_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
'''
        
        return f'''version: "3.8"

services:
  app:
    build: .
    ports:
      - "{self.port}:{self.port}"
    environment:
      - DEBUG=true
      - DATABASE_URL={'postgresql+asyncpg://user:pass@db:5432/api_db' if self.database == 'postgres' else 'sqlite+aiosqlite:///./app.db'}
    volumes:
      - .:/app
    {'depends_on:\n      - db' if self.database == 'postgres' else ''}
{db_service}
{'volumes:\n  postgres_data:' if self.database == 'postgres' else ''}
'''
    
    def _generate_tests(self) -> str:
        return '''"""API tests."""

import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient
import pytest_asyncio

from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "name" in response.json()


@pytest.mark.asyncio
async def test_docs():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/docs")
    assert response.status_code == 200
'''
    
    def _generate_env_example(self) -> str:
        return f'''# Application
DEBUG=true
PORT={self.port}
SECRET_KEY=your-secret-key-change-in-production

# Database
DATABASE_URL={'postgresql+asyncpg://user:pass@localhost:5432/api_db' if self.database == 'postgres' else 'sqlite+aiosqlite:///./app.db'}

# CORS
CORS_ORIGINS=["http://localhost:3000", "http://localhost:8080"]
'''
    
    def get_deploy_configs(self) -> Dict[str, str]:
        configs = {}
        
        # Railway
        configs["railway"] = f'''[build]
builder = "DOCKERFILE"

[deploy]
startCommand = "uvicorn app.main:app --host 0.0.0.0 --port {self.port}"
healthcheckPath = "/health"
restartPolicyType = "on_failure"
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
  ]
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

[[vm]]
  cpu_kind = "shared"
  cpus = 1
  memory_mb = 256
'''
        
        return configs
