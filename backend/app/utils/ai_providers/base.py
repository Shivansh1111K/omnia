"""Abstract base class for all AI provider adapters."""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import AsyncIterator, Dict, List, Optional, Any


class AIMessage:
    __slots__ = ("role", "content")
    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content


class AIResponse:
    __slots__ = ("content", "model", "prompt_tokens", "completion_tokens", "total_tokens", "raw")
    def __init__(
        self,
        content: str,
        model: str = "",
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
        total_tokens: int = 0,
        raw: Any = None,
    ):
        self.content = content
        self.model = model
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens
        self.total_tokens = total_tokens
        self.raw = raw


class BaseAIProvider(ABC):
    """Every AI provider adapter must implement this interface."""

    provider_name: str = "base"
    default_model: str = ""

    def __init__(self, api_key: str, base_url: Optional[str] = None, **kwargs: Any):
        self.api_key = api_key
        self.base_url = base_url

    @abstractmethod
    async def chat(
        self,
        messages: List[AIMessage],
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> AIResponse:
        """Non-streaming chat completion."""
        ...

    @abstractmethod
    async def stream_chat(
        self,
        messages: List[AIMessage],
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """Streaming chat — yields text delta chunks."""
        ...

    @abstractmethod
    async def test_connection(self) -> Dict[str, Any]:
        """Quick connectivity test. Returns dict with success/model/latency."""
        ...

    async def list_models(self) -> List[Dict[str, Any]]:
        """Return list of available models. Override per provider."""
        return []

    async def transcribe_audio(self, audio_bytes: bytes, language: str = "en") -> str:
        """Speech-to-text. Override for providers that support it."""
        raise NotImplementedError(f"{self.provider_name} does not support audio transcription")

    async def text_to_speech(self, text: str, voice_id: Optional[str] = None, speed: float = 1.0) -> bytes:
        """Text-to-speech. Override for providers that support it."""
        raise NotImplementedError(f"{self.provider_name} does not support text-to-speech")
