"""UploadedFile and UserSetting models."""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

def _now() -> datetime:
    return datetime.now(timezone.utc)

def _uuid() -> str:
    return str(uuid.uuid4())


class UploadedFile(Base):
    __tablename__ = "uploaded_files"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    original_name: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_url: Mapped[str] = mapped_column(String(500), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)   # bytes
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)
    purpose: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)   # avatar | document | chat_attachment
    extra: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="files")  # noqa: F821


class UserSetting(Base):
    __tablename__ = "user_settings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)

    # UI preferences
    theme: Mapped[str] = mapped_column(String(20), default="system")     # light | dark | system
    language: Mapped[str] = mapped_column(String(10), default="en")
    sidebar_collapsed: Mapped[bool] = mapped_column(Boolean, default=False)

    # Notification preferences
    email_notifications: Mapped[bool] = mapped_column(Boolean, default=True)
    push_notifications: Mapped[bool] = mapped_column(Boolean, default=True)
    notify_on_ai_complete: Mapped[bool] = mapped_column(Boolean, default=True)

    # AI preferences
    default_provider_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    default_model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    ai_temperature: Mapped[Optional[float]] = mapped_column(nullable=True, default=0.7)
    ai_max_tokens: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, default=2048)
    system_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Voice settings
    voice_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    voice_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    voice_speed: Mapped[Optional[float]] = mapped_column(nullable=True, default=1.0)

    # Extra JSON blob for extensible settings
    extra: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, onupdate=_now)

    user: Mapped["User"] = relationship("User", back_populates="settings")  # noqa: F821


class SystemSetting(Base):
    __tablename__ = "system_settings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_secret: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, onupdate=_now)
