"""Application configuration."""

from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    APP_NAME: str = "demo-bot"
    DEBUG: bool = False
    PORT: int = 8000
    
    # Platform specific
    WEBHOOK_SECRET: str = "change-me"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
