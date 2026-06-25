"""Dashboard and Notification schemas."""
from __future__ import annotations
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel
from app.models.notification import NotificationType


# ─── Dashboard ───────────────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    total_users: int
    active_users: int
    total_conversations: int
    total_messages: int
    total_tokens_used: int
    ai_providers_configured: int
    conversations_today: int
    messages_today: int
    new_users_this_week: int


class ChartDataPoint(BaseModel):
    label: str
    value: float
    extra: Optional[Dict[str, Any]] = None


class TimeSeriesPoint(BaseModel):
    date: str      # ISO date string
    value: float


class DashboardCharts(BaseModel):
    messages_per_day: List[TimeSeriesPoint]
    tokens_per_day: List[TimeSeriesPoint]
    provider_usage: List[ChartDataPoint]
    user_activity: List[TimeSeriesPoint]


class ActivityItem(BaseModel):
    id: str
    action: str
    resource_type: Optional[str]
    status: str
    created_at: datetime
    user_name: Optional[str]
    user_avatar: Optional[str]


class DashboardActivity(BaseModel):
    items: List[ActivityItem]
    total: int


# ─── Notifications ────────────────────────────────────────────────────────────

class NotificationRead(BaseModel):
    id: str
    type: NotificationType
    title: str
    message: Optional[str]
    link: Optional[str]
    is_read: bool
    read_at: Optional[datetime]
    extra: Optional[dict]
    created_at: datetime
    model_config = {"from_attributes": True}


class NotificationCreate(BaseModel):
    user_id: str
    type: NotificationType = NotificationType.INFO
    title: str
    message: Optional[str] = None
    link: Optional[str] = None
    extra: Optional[dict] = None


# ─── File ────────────────────────────────────────────────────────────────────

class FileRead(BaseModel):
    id: str
    original_name: str
    file_url: str
    mime_type: str
    file_size: int
    is_public: bool
    purpose: Optional[str]
    created_at: datetime
    model_config = {"from_attributes": True}
