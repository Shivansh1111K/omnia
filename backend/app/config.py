"""
Application configuration — reads from environment variables / .env file.
All settings are type-validated by Pydantic Settings.
"""

from __future__ import annotations

import secrets
from functools import lru_cache
from pathlib import Path
from typing import List, Optional

from pydantic import AnyHttpUrl, EmailStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ─── Application ─────────────────────────────────────────────────────────
    APP_NAME: str = "AI SaaS Platform"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = False
    SECRET_KEY: str = secrets.token_hex(32)
    API_V1_PREFIX: str = "/api/v1"
    ALLOWED_HOSTS: str = "*"

    # ─── Database ────────────────────────────────────────────────────────────
    DATABASE_URL: str = "sqlite+aiosqlite:///./app.db"
    DATABASE_ECHO: bool = False

    # ─── Authentication ──────────────────────────────────────────────────────
    JWT_SECRET_KEY: str = secrets.token_hex(64)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    PASSWORD_RESET_EXPIRE_MINUTES: int = 60
    EMAIL_VERIFY_EXPIRE_HOURS: int = 24

    # ─── CORS ────────────────────────────────────────────────────────────────
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173,http://localhost:8080"
    CORS_ALLOW_CREDENTIALS: bool = True

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    # ─── File Uploads ────────────────────────────────────────────────────────
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE_MB: int = 10
    ALLOWED_IMAGE_TYPES: str = "image/jpeg,image/png,image/gif,image/webp"
    ALLOWED_DOC_TYPES: str = "application/pdf,text/plain,text/csv"

    @property
    def max_file_size_bytes(self) -> int:
        return self.MAX_FILE_SIZE_MB * 1024 * 1024

    @property
    def allowed_mime_types(self) -> List[str]:
        img = [t.strip() for t in self.ALLOWED_IMAGE_TYPES.split(",")]
        doc = [t.strip() for t in self.ALLOWED_DOC_TYPES.split(",")]
        return img + doc

    # ─── Rate Limiting ───────────────────────────────────────────────────────
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_AUTH_PER_MINUTE: int = 10
    RATE_LIMIT_AI_PER_MINUTE: int = 20

    # ─── Email ───────────────────────────────────────────────────────────────
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = "noreply@example.com"
    SMTP_FROM_NAME: str = "AI SaaS Platform"
    SMTP_TLS: bool = True
    EMAIL_ENABLED: bool = False

    # ─── AI Providers ────────────────────────────────────────────────────────
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    GOOGLE_API_KEY: str = ""
    GROQ_API_KEY: str = ""
    HUGGINGFACE_API_KEY: str = ""
    COHERE_API_KEY: str = ""
    MISTRAL_API_KEY: str = ""
    TOGETHER_API_KEY: str = ""
    PERPLEXITY_API_KEY: str = ""
    DEFAULT_AI_PROVIDER: str = "auto"
    DEFAULT_AI_MODEL: str = "auto"

    # ─── Logging ─────────────────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_DIR: str = "./logs"
    LOG_ROTATION: str = "100 MB"
    LOG_RETENTION: str = "30 days"

    # ─── Admin Setup ─────────────────────────────────────────────────────────
    ADMIN_EMAIL: str = "admin@example.com"
    ADMIN_PASSWORD: str = "ChangeMe123!"
    ADMIN_USERNAME: str = "admin"

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    @property
    def upload_path(self) -> Path:
        p = Path(self.UPLOAD_DIR)
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def log_path(self) -> Path:
        p = Path(self.LOG_DIR)
        p.mkdir(parents=True, exist_ok=True)
        return p

    def get_env_ai_providers(self) -> dict:
        """Return a dict of provider_name -> api_key for all non-empty env keys."""
        providers = {}
        mapping = {
            "anthropic": self.ANTHROPIC_API_KEY,
            "openai": self.OPENAI_API_KEY,
            "google": self.GOOGLE_API_KEY,
            "groq": self.GROQ_API_KEY,
            "huggingface": self.HUGGINGFACE_API_KEY,
            "cohere": self.COHERE_API_KEY,
            "mistral": self.MISTRAL_API_KEY,
            "together": self.TOGETHER_API_KEY,
            "perplexity": self.PERPLEXITY_API_KEY,
        }
        for name, key in mapping.items():
            if key and key.strip():
                providers[name] = key.strip()
        return providers


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance — import this everywhere."""
    return Settings()


settings = get_settings()
