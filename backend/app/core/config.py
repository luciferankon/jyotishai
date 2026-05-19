"""Application configuration using pydantic-settings."""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    APP_NAME: str = "JyotishAI"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    API_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://jyotishai:jyotishai@localhost:5432/jyotishai"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # AI
    ANTHROPIC_API_KEY: str = ""
    AI_MODEL: str = "claude-sonnet-4-20250514"
    AI_CHAT_RATE_LIMIT: int = 10  # messages per day per user (Phase 1)

    # Firebase
    FIREBASE_PROJECT_ID: str = ""

    # Astrology
    AYANAMSA: str = "LAHIRI"  # Chitrapaksha — non-negotiable for Vedic
    HOUSE_SYSTEM: str = "W"  # Whole Sign — standard for Vedic astrology
    DEFAULT_TIMEZONE: str = "Asia/Kolkata"

    # Content generation
    DAILY_CONTENT_GENERATION_HOUR: int = 5  # 5 AM IST
    PANCHANG_CACHE_DAYS: int = 30

    # Notifications
    FCM_SERVER_KEY: str = ""

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "https://jyotishai.com"]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
