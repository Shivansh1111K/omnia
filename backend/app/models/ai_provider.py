"""AI Provider model — stores encrypted API keys per user."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum as PyEnum
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _uuid() -> str:
    return str(uuid.uuid4())


class ProviderType(str, PyEnum):
    ANTHROPIC   = "anthropic"
    OPENAI      = "openai"
    GOOGLE      = "google"
    GROQ        = "groq"
    HUGGINGFACE = "huggingface"
    COHERE      = "cohere"
    MISTRAL     = "mistral"
    TOGETHER    = "together"
    PERPLEXITY  = "perplexity"
    CUSTOM      = "custom"


class AIProvider(Base):
    __tablename__ = "ai_providers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    provider_type: Mapped[ProviderType] = mapped_column(Enum(ProviderType), nullable=False)

    # Encrypted API key (Fernet-encrypted)
    encrypted_api_key: Mapped[str] = mapped_column(Text, nullable=False)
    key_masked: Mapped[str] = mapped_column(String(30), nullable=False)  # e.g. "sk-ant-...XYZ"

    # Optional base URL for self-hosted or proxy
    base_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Default model to use for this provider
    default_model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)

    # Last test result
    last_tested_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    last_test_success: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    last_test_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Usage stats (cumulative)
    total_requests: Mapped[int] = mapped_column(Integer, default=0)
    total_tokens_used: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, onupdate=_now)

    user: Mapped["User"] = relationship("User", back_populates="ai_providers")  # noqa: F821

    def __repr__(self) -> str:
        return f"<AIProvider id={self.id} type={self.provider_type} user={self.user_id}>"
