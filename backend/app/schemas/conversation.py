"""Conversation and AI chat Pydantic schemas."""
from __future__ import annotations
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from app.models.conversation import MessageRole, ConversationStatus


# ─── Message ─────────────────────────────────────────────────────────────────

class MessageRead(BaseModel):
    id: str
    conversation_id: str
    role: MessageRole
    content: str
    model: Optional[str]
    provider_type: Optional[str]
    prompt_tokens: Optional[int]
    completion_tokens: Optional[int]
    total_tokens: Optional[int]
    audio_url: Optional[str]
    is_voice_message: bool
    is_error: bool
    error_message: Optional[str]
    created_at: datetime
    model_config = {"from_attributes": True}


# ─── Conversation ─────────────────────────────────────────────────────────────

class ConversationCreate(BaseModel):
    title: str = Field(default="New Conversation", max_length=255)
    system_prompt: Optional[str] = None
    model: Optional[str] = None
    provider_id: Optional[str] = None


class ConversationUpdate(BaseModel):
    title: Optional[str] = Field(default=None, max_length=255)
    system_prompt: Optional[str] = None
    model: Optional[str] = None
    status: Optional[ConversationStatus] = None


class ConversationRead(BaseModel):
    id: str
    title: str
    system_prompt: Optional[str]
    model: Optional[str]
    provider_type: Optional[str]
    status: ConversationStatus
    message_count: int
    total_tokens: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}


class ConversationDetail(ConversationRead):
    messages: List[MessageRead] = []


# ─── Chat Request / Response ──────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: MessageRole
    content: str


class ChatRequest(BaseModel):
    """POST /ai/chat — send a message and get a reply."""
    conversation_id: Optional[str] = None     # None = create new conversation
    message: str = Field(min_length=1, max_length=32000)
    provider_id: Optional[str] = None         # None = use default provider
    model: Optional[str] = None               # None = use provider default
    system_prompt: Optional[str] = None
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(default=None, ge=1, le=32000)
    stream: bool = False
    # History override (if not using conversation_id)
    history: Optional[List[ChatMessage]] = None


class ChatResponse(BaseModel):
    conversation_id: str
    message: MessageRead
    usage: Optional[Dict[str, int]] = None


# ─── Voice ───────────────────────────────────────────────────────────────────

class VoiceTranscribeRequest(BaseModel):
    """Used for voice-to-text; audio file uploaded via multipart."""
    language: Optional[str] = "en"


class VoiceTranscribeResponse(BaseModel):
    text: str
    language: Optional[str]
    confidence: Optional[float]


class TextToSpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    voice_id: Optional[str] = None    # provider-specific voice
    speed: float = Field(default=1.0, ge=0.25, le=4.0)
    provider_id: Optional[str] = None
