"""User Pydantic schemas."""
from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from app.models.user import UserRole, UserStatus


class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None
    bio: Optional[str] = None
    phone: Optional[str] = None
    timezone: str = "UTC"
    locale: str = "en"


class UserRead(UserBase):
    id: str
    role: UserRole
    status: UserStatus
    is_active: bool
    is_superuser: bool
    email_verified: bool
    avatar_url: Optional[str] = None
    last_login_at: Optional[datetime] = None
    login_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, max_length=100)
    bio: Optional[str] = Field(default=None, max_length=500)
    phone: Optional[str] = Field(default=None, max_length=20)
    timezone: Optional[str] = Field(default=None, max_length=50)
    locale: Optional[str] = Field(default=None, max_length=10)


class UserAdminUpdate(UserUpdate):
    role: Optional[UserRole] = None
    status: Optional[UserStatus] = None
    is_active: Optional[bool] = None
    email_verified: Optional[bool] = None


class UserListFilter(BaseModel):
    search: Optional[str] = None
    role: Optional[UserRole] = None
    status: Optional[UserStatus] = None
    is_active: Optional[bool] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class UserSettingsRead(BaseModel):
    theme: str
    language: str
    sidebar_collapsed: bool
    email_notifications: bool
    push_notifications: bool
    notify_on_ai_complete: bool
    default_provider_id: Optional[str]
    default_model: Optional[str]
    ai_temperature: Optional[float]
    ai_max_tokens: Optional[int]
    system_prompt: Optional[str]
    voice_enabled: bool
    voice_id: Optional[str]
    voice_speed: Optional[float]
    extra: Optional[dict]

    model_config = {"from_attributes": True}


class UserSettingsUpdate(BaseModel):
    theme: Optional[str] = Field(default=None, pattern="^(light|dark|system)$")
    language: Optional[str] = None
    sidebar_collapsed: Optional[bool] = None
    email_notifications: Optional[bool] = None
    push_notifications: Optional[bool] = None
    notify_on_ai_complete: Optional[bool] = None
    default_provider_id: Optional[str] = None
    default_model: Optional[str] = None
    ai_temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0)
    ai_max_tokens: Optional[int] = Field(default=None, ge=1, le=32000)
    system_prompt: Optional[str] = None
    voice_enabled: Optional[bool] = None
    voice_id: Optional[str] = None
    voice_speed: Optional[float] = Field(default=None, ge=0.25, le=4.0)
    extra: Optional[dict] = None
