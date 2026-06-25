"""AI endpoints — chat (sync + streaming), voice, provider management."""
from __future__ import annotations

import io
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from fastapi.responses import Response, StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.repositories import AIProviderRepository, ConversationRepository
from app.schemas.ai_provider import (
    AIProviderCreate, AIProviderRead, AIProviderTestResult, AIProviderUpdate,
    AvailableModelsResponse,
)
from app.schemas.common import MessageResponse, SuccessResponse, paginate
from app.schemas.conversation import (
    ChatRequest, ChatResponse, ConversationCreate, ConversationDetail,
    ConversationRead, ConversationUpdate, TextToSpeechRequest,
    VoiceTranscribeResponse,
)
from app.services.ai_service import AIService

router = APIRouter(prefix="/ai", tags=["AI"])


# ══════════════════════════════════════════════════════════════════
# PROVIDER MANAGEMENT
# ══════════════════════════════════════════════════════════════════

@router.get("/providers", response_model=SuccessResponse[list])
async def list_providers(
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List all AI providers configured by the current user."""
    repo = AIProviderRepository(db)
    providers = await repo.get_user_providers(user.id)
    data = [AIProviderRead.model_validate(p).model_dump() for p in providers]
    return {"success": True, "data": data}


@router.post("/providers", response_model=SuccessResponse[AIProviderRead], status_code=status.HTTP_201_CREATED)
async def add_provider(
    body: AIProviderCreate,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Add an AI provider by pasting an API key.
    The backend **auto-detects** the provider type from the key pattern:
    - `sk-ant-…`  → Anthropic Claude
    - `sk-…`      → OpenAI
    - `AIza…`     → Google Gemini
    - `gsk_…`     → Groq
    - `hf_…`      → Hugging Face
    - 40-char hex → Cohere
    - 32-char hex → Mistral
    - `pplx-…`    → Perplexity
    """
    svc = AIService(db)
    provider = await svc.add_provider(
        user_id=user.id,
        api_key=body.api_key,
        name=body.name,
        provider_type=body.provider_type.value if body.provider_type else None,
        base_url=body.base_url,
        default_model=body.default_model,
        is_default=body.is_default,
    )
    return {"success": True, "data": AIProviderRead.model_validate(provider), "message": f"Provider '{provider.name}' added successfully"}


@router.get("/providers/{provider_id}", response_model=SuccessResponse[AIProviderRead])
async def get_provider(
    provider_id: str,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    repo = AIProviderRepository(db)
    provider = await repo.get_user_provider(user.id, provider_id)
    if not provider:
        from app.core.exceptions import ProviderNotFoundError
        raise ProviderNotFoundError()
    return {"success": True, "data": AIProviderRead.model_validate(provider)}


@router.put("/providers/{provider_id}", response_model=SuccessResponse[AIProviderRead])
async def update_provider(
    provider_id: str,
    body: AIProviderUpdate,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    svc = AIService(db)
    updated = await svc.update_provider(user.id, provider_id, **body.model_dump(exclude_none=True))
    return {"success": True, "data": AIProviderRead.model_validate(updated)}


@router.delete("/providers/{provider_id}", response_model=MessageResponse)
async def delete_provider(
    provider_id: str,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    svc = AIService(db)
    await svc.delete_provider(user.id, provider_id)
    return {"success": True, "message": "Provider deleted"}


@router.post("/providers/{provider_id}/test", response_model=SuccessResponse[AIProviderTestResult])
async def test_provider(
    provider_id: str,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Test connectivity to an AI provider and measure latency."""
    svc = AIService(db)
    result = await svc.test_provider(user.id, provider_id)
    return {"success": True, "data": result}


@router.get("/models", response_model=SuccessResponse[AvailableModelsResponse])
async def list_models(
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Return all models available across the user's configured providers."""
    svc = AIService(db)
    data = await svc.list_available_models(user.id)
    return {"success": True, "data": data}


# ══════════════════════════════════════════════════════════════════
# CONVERSATIONS
# ══════════════════════════════════════════════════════════════════

@router.get("/conversations", response_model=dict)
async def list_conversations(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    repo = ConversationRepository(db)
    convs, total = await repo.get_user_conversations(user.id, page, page_size)
    return {
        "success": True,
        **paginate([ConversationRead.model_validate(c).model_dump() for c in convs], total, page, page_size),
    }


@router.post("/conversations", response_model=SuccessResponse[ConversationRead], status_code=status.HTTP_201_CREATED)
async def create_conversation(
    body: ConversationCreate,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    repo = ConversationRepository(db)
    conv = await repo.create(
        user_id=user.id,
        title=body.title,
        system_prompt=body.system_prompt,
        model=body.model,
        provider_id=body.provider_id,
    )
    return {"success": True, "data": ConversationRead.model_validate(conv)}


@router.get("/conversations/{conversation_id}", response_model=SuccessResponse[ConversationDetail])
async def get_conversation(
    conversation_id: str,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    repo = ConversationRepository(db)
    conv = await repo.get_with_messages(conversation_id, user.id)
    if not conv:
        from app.core.exceptions import ConversationNotFoundError
        raise ConversationNotFoundError()
    return {"success": True, "data": ConversationDetail.model_validate(conv)}


@router.put("/conversations/{conversation_id}", response_model=SuccessResponse[ConversationRead])
async def update_conversation(
    conversation_id: str,
    body: ConversationUpdate,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    repo = ConversationRepository(db)
    conv = await repo.get_with_messages(conversation_id, user.id)
    if not conv:
        from app.core.exceptions import ConversationNotFoundError
        raise ConversationNotFoundError()
    for k, v in body.model_dump(exclude_none=True).items():
        setattr(conv, k, v)
    await db.flush()
    return {"success": True, "data": ConversationRead.model_validate(conv)}


@router.delete("/conversations/{conversation_id}", response_model=MessageResponse)
async def delete_conversation(
    conversation_id: str,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    from datetime import datetime, timezone
    repo = ConversationRepository(db)
    conv = await repo.get_with_messages(conversation_id, user.id)
    if not conv:
        from app.core.exceptions import ConversationNotFoundError
        raise ConversationNotFoundError()
    conv.deleted_at = datetime.now(timezone.utc)
    await db.flush()
    return {"success": True, "message": "Conversation deleted"}


# ══════════════════════════════════════════════════════════════════
# CHAT — non-streaming
# ══════════════════════════════════════════════════════════════════

@router.post("/chat", response_model=SuccessResponse[dict])
async def chat(
    body: ChatRequest,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Send a message and receive a complete AI response.
    - Pass `conversation_id` to continue an existing conversation.
    - Omit `conversation_id` to auto-create a new one.
    - Pass `stream: true` to use the streaming endpoint instead.
    - `provider_id` is optional — uses the user's default provider if omitted.
    """
    svc = AIService(db)
    result = await svc.chat(
        user_id=user.id,
        message=body.message,
        conversation_id=body.conversation_id,
        provider_id=body.provider_id,
        model=body.model,
        system_prompt=body.system_prompt,
        temperature=body.temperature or 0.7,
        max_tokens=body.max_tokens or 2048,
        history=[m.model_dump() for m in body.history] if body.history else None,
    )
    from app.schemas.conversation import MessageRead
    return {
        "success": True,
        "data": {
            "conversation_id": result["conversation_id"],
            "message": MessageRead.model_validate(result["message"]).model_dump(),
            "usage": result.get("usage"),
        },
    }


# ══════════════════════════════════════════════════════════════════
# CHAT — Server-Sent Events streaming
# ══════════════════════════════════════════════════════════════════

@router.post("/chat/stream")
async def chat_stream(
    body: ChatRequest,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Streaming chat via **Server-Sent Events (SSE)**.

    Event types emitted:
    ```
    data: {"type":"start",  "conversation_id":"..."}
    data: {"type":"chunk",  "content":"Hello"}
    data: {"type":"chunk",  "content":", world"}
    data: {"type":"done",   "message_id":"..."}
    data: [DONE]
    ```

    Frontend usage:
    ```js
    const es = await fetch('/api/v1/ai/chat/stream', {
      method:'POST', headers:{Authorization:'Bearer '+token, 'Content-Type':'application/json'},
      body: JSON.stringify({message:'Hello', stream:true})
    });
    const reader = es.body.getReader();
    // read chunks…
    ```
    """
    svc = AIService(db)

    async def event_generator():
        async for chunk in svc.stream_chat(
            user_id=user.id,
            message=body.message,
            conversation_id=body.conversation_id,
            provider_id=body.provider_id,
            model=body.model,
            system_prompt=body.system_prompt,
            temperature=body.temperature or 0.7,
            max_tokens=body.max_tokens or 2048,
        ):
            yield chunk

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",       # disable nginx buffering
            "Connection": "keep-alive",
        },
    )


# ══════════════════════════════════════════════════════════════════
# VOICE — Speech-to-Text + Text-to-Speech
# ══════════════════════════════════════════════════════════════════

@router.post("/voice/transcribe", response_model=SuccessResponse[VoiceTranscribeResponse])
async def transcribe_audio(
    audio: UploadFile = File(..., description="Audio file (webm, mp3, wav, m4a, ogg)"),
    language: str = Form(default="en"),
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Convert speech to text (STT) using the best available provider.
    Prefers OpenAI Whisper; falls back to other providers.
    Upload audio as `multipart/form-data` with field name `audio`.
    """
    svc = AIService(db)
    audio_bytes = await audio.read()
    text = await svc.transcribe_audio(user.id, audio_bytes, language)
    return {
        "success": True,
        "data": {"text": text, "language": language, "confidence": None},
    }


@router.post("/voice/speak")
async def text_to_speech(
    body: TextToSpeechRequest,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Convert text to speech (TTS).
    Returns raw **audio/mpeg** bytes.
    Frontend: `new Audio(URL.createObjectURL(await response.blob())).play()`
    """
    svc = AIService(db)
    audio_bytes = await svc.text_to_speech(
        user_id=user.id,
        text=body.text,
        voice_id=body.voice_id,
        speed=body.speed,
        provider_id=body.provider_id,
    )
    return Response(content=audio_bytes, media_type="audio/mpeg")


@router.post("/voice/chat", response_model=SuccessResponse[dict])
async def voice_chat(
    audio: UploadFile = File(..., description="User voice audio"),
    conversation_id: Optional[str] = Form(default=None),
    provider_id: Optional[str] = Form(default=None),
    language: str = Form(default="en"),
    tts_voice: Optional[str] = Form(default=None),
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Full voice round-trip:
    1. Transcribe user audio → text (STT)
    2. Send text to AI → get text response
    3. Convert AI response → audio (TTS)
    Returns JSON with transcript, AI text reply, and base64 audio.
    """
    import base64
    svc = AIService(db)

    # STT
    audio_bytes = await audio.read()
    transcript = await svc.transcribe_audio(user.id, audio_bytes, language)

    # Chat
    result = await svc.chat(
        user_id=user.id,
        message=transcript,
        conversation_id=conversation_id,
        provider_id=provider_id,
    )
    ai_text = result["message"].content

    # TTS
    try:
        tts_bytes = await svc.text_to_speech(user.id, ai_text, tts_voice, provider_id=provider_id)
        audio_b64 = base64.b64encode(tts_bytes).decode()
    except NotImplementedError:
        audio_b64 = None

    from app.schemas.conversation import MessageRead
    return {
        "success": True,
        "data": {
            "transcript": transcript,
            "conversation_id": result["conversation_id"],
            "message": MessageRead.model_validate(result["message"]).model_dump(),
            "audio_base64": audio_b64,
        },
    }
