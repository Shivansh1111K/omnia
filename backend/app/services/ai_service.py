"""AI Service — routes chat requests to the right provider, handles streaming."""
from __future__ import annotations
import asyncio
import json
import time
from typing import Any, AsyncIterator, Dict, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.exceptions import (
    ProviderNotFoundError, NoAIProviderConfiguredError,
    AIProviderError, ConversationNotFoundError,
)
from app.core.logging_config import logger
from app.core.security import decrypt_api_key, encrypt_api_key, mask_api_key
from app.models.ai_provider import AIProvider, ProviderType
from app.models.conversation import MessageRole
from app.repositories import (
    AIProviderRepository, ConversationRepository, NotificationRepository,
)
from app.utils.ai_providers import (
    AIMessage, get_provider, detect_provider_type,
    get_default_model, get_provider_display_name, from_env,
)
from app.utils.ai_providers.registry import _classes


class AIService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.providers = AIProviderRepository(db)
        self.conversations = ConversationRepository(db)
        self.notifications = NotificationRepository(db)

    # ── Provider management ───────────────────────────────────────────────────

    async def add_provider(
        self,
        user_id: str,
        api_key: str,
        name: Optional[str] = None,
        provider_type: Optional[str] = None,
        base_url: Optional[str] = None,
        default_model: Optional[str] = None,
        is_default: bool = False,
    ) -> AIProvider:
        """Auto-detect provider from key, encrypt, and store."""
        ptype = provider_type or detect_provider_type(api_key)
        if not ptype:
            raise AIProviderError("Cannot detect provider type from this API key. Please specify it manually.")

        if is_default:
            await self.providers.unset_all_defaults(user_id)

        dm = default_model or get_default_model(ptype)
        display = name or get_provider_display_name(ptype)

        provider = await self.providers.create(
            user_id=user_id,
            name=display,
            provider_type=ProviderType(ptype),
            encrypted_api_key=encrypt_api_key(api_key),
            key_masked=mask_api_key(api_key),
            base_url=base_url,
            default_model=dm,
            is_default=is_default,
        )
        logger.info("AI provider added: type={t} user={u}", t=ptype, u=user_id)
        return provider

    async def update_provider(self, user_id: str, provider_id: str, **kwargs) -> AIProvider:
        provider = await self.providers.get_user_provider(user_id, provider_id)
        if not provider:
            raise ProviderNotFoundError()

        if kwargs.get("is_default") and not provider.is_default:
            await self.providers.unset_all_defaults(user_id)

        if "api_key" in kwargs and kwargs["api_key"]:
            new_key = kwargs.pop("api_key")
            kwargs["encrypted_api_key"] = encrypt_api_key(new_key)
            kwargs["key_masked"] = mask_api_key(new_key)

        return await self.providers.update(provider, **{k: v for k, v in kwargs.items() if v is not None})

    async def delete_provider(self, user_id: str, provider_id: str) -> None:
        provider = await self.providers.get_user_provider(user_id, provider_id)
        if not provider:
            raise ProviderNotFoundError()
        await self.providers.delete(provider)

    async def test_provider(self, user_id: str, provider_id: str) -> Dict[str, Any]:
        provider = await self.providers.get_user_provider(user_id, provider_id)
        if not provider:
            raise ProviderNotFoundError()

        adapter = self._build_adapter(provider)
        t0 = time.perf_counter()
        result = await adapter.test_connection()
        result["latency_ms"] = int((time.perf_counter() - t0) * 1000)

        # Persist test result
        provider.last_tested_at = __import__("datetime").datetime.now(__import__("datetime").timezone.utc)
        provider.last_test_success = result.get("success", False)
        provider.last_test_error = result.get("error")
        await self.db.flush()
        return result

    async def list_available_models(self, user_id: str) -> Dict[str, Any]:
        user_providers = await self.providers.get_user_providers(user_id)
        all_models = []
        configured = []
        for p in user_providers:
            if not p.is_active:
                continue
            try:
                adapter = self._build_adapter(p)
                models = await adapter.list_models()
                for m in models:
                    all_models.append({**m, "provider": p.provider_type.value, "provider_id": p.id})
                configured.append(p.provider_type.value)
            except Exception as e:
                logger.warning("Failed to list models for provider {id}: {e}", id=p.id, e=e)
        return {"models": all_models, "providers_configured": configured}

    # ── Chat ─────────────────────────────────────────────────────────────────

    async def chat(
        self,
        user_id: str,
        message: str,
        conversation_id: Optional[str] = None,
        provider_id: Optional[str] = None,
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        history: Optional[List[Dict]] = None,
    ) -> Dict[str, Any]:
        """Non-streaming chat. Returns dict with conversation_id and assistant message."""

        adapter, provider = await self._resolve_adapter(user_id, provider_id)

        # Build or load conversation
        if conversation_id:
            conv = await self.conversations.get_with_messages(conversation_id, user_id)
            if not conv:
                raise ConversationNotFoundError()
        else:
            conv = await self.conversations.create(
                user_id=user_id,
                provider_id=provider.id if provider else None,
                model=model or (provider.default_model if provider else None),
                provider_type=provider.provider_type.value if provider else None,
                system_prompt=system_prompt,
            )
            conversation_id = conv.id

        # Save user message
        await self.conversations.add_message(
            conversation_id, role=MessageRole.USER, content=message
        )

        # Build messages list for provider
        ai_messages = self._build_ai_messages(conv, message, history)

        # Call provider
        try:
            resp = await adapter.chat(
                messages=ai_messages,
                model=model or (provider.default_model if provider else None),
                system_prompt=system_prompt or (conv.system_prompt if conv else None),
                temperature=temperature,
                max_tokens=max_tokens,
            )
        except Exception as exc:
            logger.error("AI provider error: {exc}", exc=str(exc))
            err_msg = await self.conversations.add_message(
                conversation_id, role=MessageRole.ASSISTANT,
                content=f"Error: {exc}", is_error=True, error_message=str(exc),
            )
            raise AIProviderError(str(exc))

        # Save assistant message
        asst_msg = await self.conversations.add_message(
            conversation_id,
            role=MessageRole.ASSISTANT,
            content=resp.content,
            model=resp.model,
            provider_type=provider.provider_type.value if provider else None,
            prompt_tokens=resp.prompt_tokens,
            completion_tokens=resp.completion_tokens,
            total_tokens=resp.total_tokens,
        )

        # Update provider usage stats
        if provider:
            provider.total_requests += 1
            provider.total_tokens_used += resp.total_tokens
            await self.db.flush()

        return {
            "conversation_id": conversation_id,
            "message": asst_msg,
            "usage": {
                "prompt_tokens": resp.prompt_tokens,
                "completion_tokens": resp.completion_tokens,
                "total_tokens": resp.total_tokens,
            },
        }

    async def stream_chat(
        self,
        user_id: str,
        message: str,
        conversation_id: Optional[str] = None,
        provider_id: Optional[str] = None,
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> AsyncIterator[str]:
        """SSE streaming chat. Yields Server-Sent Event strings."""

        adapter, provider = await self._resolve_adapter(user_id, provider_id)

        if conversation_id:
            conv = await self.conversations.get_with_messages(conversation_id, user_id)
            if not conv:
                raise ConversationNotFoundError()
        else:
            conv = await self.conversations.create(
                user_id=user_id,
                provider_id=provider.id if provider else None,
                model=model or (provider.default_model if provider else None),
                provider_type=provider.provider_type.value if provider else None,
                system_prompt=system_prompt,
            )
            conversation_id = conv.id

        await self.conversations.add_message(conversation_id, role=MessageRole.USER, content=message)

        ai_messages = self._build_ai_messages(conv, message)

        # Send conversation_id first so the client knows which conversation was created
        yield f"data: {json.dumps({'type': 'start', 'conversation_id': conversation_id})}\n\n"

        full_response = ""
        try:
            async for chunk in adapter.stream_chat(
                messages=ai_messages,
                model=model or (provider.default_model if provider else None),
                system_prompt=system_prompt or (conv.system_prompt if conv else None),
                temperature=temperature,
                max_tokens=max_tokens,
            ):
                full_response += chunk
                yield f"data: {json.dumps({'type': 'chunk', 'content': chunk})}\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'type': 'error', 'message': str(exc)})}\n\n"
            return

        # Persist the full response
        asst_msg = await self.conversations.add_message(
            conversation_id,
            role=MessageRole.ASSISTANT,
            content=full_response,
            model=model or (provider.default_model if provider else None),
            provider_type=provider.provider_type.value if provider else None,
        )
        if provider:
            provider.total_requests += 1
            await self.db.flush()

        yield f"data: {json.dumps({'type': 'done', 'message_id': asst_msg.id})}\n\n"
        yield "data: [DONE]\n\n"

    # ── Voice ─────────────────────────────────────────────────────────────────

    async def transcribe_audio(self, user_id: str, audio_bytes: bytes, language: str = "en") -> str:
        """Speech-to-text using the best available provider (OpenAI Whisper preferred)."""
        # Try OpenAI first (best STT), fall back to others
        user_providers = await self.providers.get_user_providers(user_id)
        for p in user_providers:
            if p.provider_type == ProviderType.OPENAI and p.is_active:
                adapter = self._build_adapter(p)
                return await adapter.transcribe_audio(audio_bytes, language)

        # Fall back to any provider that supports it
        for p in user_providers:
            if p.is_active:
                try:
                    adapter = self._build_adapter(p)
                    return await adapter.transcribe_audio(audio_bytes, language)
                except NotImplementedError:
                    continue

        raise NoAIProviderConfiguredError("No provider configured with audio transcription support")

    async def text_to_speech(
        self, user_id: str, text: str, voice_id: Optional[str] = None, speed: float = 1.0, provider_id: Optional[str] = None,
    ) -> bytes:
        """Text-to-speech. Returns raw audio bytes (mp3/wav)."""
        adapter, provider = await self._resolve_adapter(user_id, provider_id)
        return await adapter.text_to_speech(text, voice_id, speed)

    # ── Internal helpers ─────────────────────────────────────────────────────

    def _build_adapter(self, provider: AIProvider):
        api_key = decrypt_api_key(provider.encrypted_api_key)
        return get_provider(api_key, provider.provider_type.value, provider.base_url)

    async def _resolve_adapter(self, user_id: str, provider_id: Optional[str] = None):
        """Find the right provider adapter for this user request."""
        provider: Optional[AIProvider] = None

        if provider_id:
            provider = await self.providers.get_user_provider(user_id, provider_id)
            if not provider:
                raise ProviderNotFoundError()
        else:
            provider = await self.providers.get_user_default(user_id)

        if not provider:
            # Fall back to env-configured providers
            env_adapter = from_env(settings)
            if env_adapter:
                return env_adapter, None
            raise NoAIProviderConfiguredError()

        return self._build_adapter(provider), provider

    def _build_ai_messages(self, conv, new_message: str, extra_history: Optional[List] = None) -> List[AIMessage]:
        messages: List[AIMessage] = []
        if hasattr(conv, "messages") and conv.messages:
            for m in conv.messages[-20:]:   # limit context window
                messages.append(AIMessage(m.role.value, m.content))
        elif extra_history:
            for m in extra_history:
                messages.append(AIMessage(m["role"], m["content"]))
        messages.append(AIMessage("user", new_message))
        return messages
