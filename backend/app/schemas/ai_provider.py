"""AI Provider Pydantic schemas."""
from __future__ import annotations
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator
from app.models.ai_provider import ProviderType


class AIProviderCreate(BaseModel):
    """Used when user adds a new provider by pasting an API key."""
    api_key: str = Field(min_length=10, description="API key — provider type is auto-detected")
    name: Optional[str] = None
    provider_type: Optional[ProviderType] = None   # auto-detected if None
    base_url: Optional[str] = None
    default_model: Optional[str] = None
    is_default: bool = False


class AIProviderUpdate(BaseModel):
    name: Optional[str] = None
    api_key: Optional[str] = None       # None = don't change
    base_url: Optional[str] = None
    default_model: Optional[str] = None
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None


class AIProviderRead(BaseModel):
    id: str
    name: str
    provider_type: ProviderType
    key_masked: str
    base_url: Optional[str]
    default_model: Optional[str]
    is_active: bool
    is_default: bool
    last_tested_at: Optional[datetime]
    last_test_success: Optional[bool]
    last_test_error: Optional[str]
    total_requests: int
    total_tokens_used: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AIProviderTestResult(BaseModel):
    success: bool
    provider_type: str
    model_used: Optional[str] = None
    response_preview: Optional[str] = None
    latency_ms: Optional[int] = None
    error: Optional[str] = None


class ModelInfo(BaseModel):
    id: str
    name: str
    provider: str
    context_window: Optional[int] = None
    is_free: bool = False
    supports_vision: bool = False
    supports_streaming: bool = True
    description: Optional[str] = None


class AvailableModelsResponse(BaseModel):
    models: List[ModelInfo]
    providers_configured: List[str]
