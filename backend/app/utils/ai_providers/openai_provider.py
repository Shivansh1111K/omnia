"""OpenAI adapter — supports GPT-4o-mini (free/cheap), TTS, Whisper STT."""
from __future__ import annotations
import time
from typing import Any, AsyncIterator, Dict, List, Optional
from openai import AsyncOpenAI
from app.utils.ai_providers.base import AIMessage, AIResponse, BaseAIProvider


class OpenAIProvider(BaseAIProvider):
    provider_name = "openai"
    default_model = "gpt-4o-mini"

    MODELS = [
        {"id": "gpt-4o-mini",      "name": "GPT-4o Mini",      "context": 128000, "free": True,  "vision": True},
        {"id": "gpt-4o",           "name": "GPT-4o",            "context": 128000, "free": False, "vision": True},
        {"id": "gpt-4-turbo",      "name": "GPT-4 Turbo",       "context": 128000, "free": False, "vision": True},
        {"id": "gpt-3.5-turbo",    "name": "GPT-3.5 Turbo",     "context": 16385,  "free": True,  "vision": False},
        {"id": "o1-mini",          "name": "o1 Mini",           "context": 128000, "free": False, "vision": False},
    ]

    def __init__(self, api_key: str, base_url: Optional[str] = None, **kwargs: Any):
        super().__init__(api_key, base_url)
        self._client = AsyncOpenAI(
            api_key=api_key,
            **({"base_url": base_url} if base_url else {}),
        )

    def _build_messages(self, messages: List[AIMessage], system_prompt: Optional[str]) -> List[Dict]:
        result = []
        if system_prompt:
            result.append({"role": "system", "content": system_prompt})
        for m in messages:
            result.append({"role": m.role, "content": m.content})
        return result

    async def chat(
        self,
        messages: List[AIMessage],
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> AIResponse:
        api_msgs = self._build_messages(messages, system_prompt)
        resp = await self._client.chat.completions.create(
            model=model or self.default_model,
            messages=api_msgs,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        choice = resp.choices[0]
        usage = resp.usage
        return AIResponse(
            content=choice.message.content or "",
            model=resp.model,
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            total_tokens=usage.total_tokens if usage else 0,
        )

    async def stream_chat(
        self,
        messages: List[AIMessage],
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        api_msgs = self._build_messages(messages, system_prompt)
        stream = await self._client.chat.completions.create(
            model=model or self.default_model,
            messages=api_msgs,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta

    async def test_connection(self) -> Dict[str, Any]:
        t0 = time.perf_counter()
        try:
            resp = await self._client.chat.completions.create(
                model=self.default_model,
                messages=[{"role": "user", "content": "Hi"}],
                max_tokens=5,
            )
            latency = int((time.perf_counter() - t0) * 1000)
            return {"success": True, "model": resp.model, "latency_ms": latency}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def transcribe_audio(self, audio_bytes: bytes, language: str = "en") -> str:
        """Whisper STT."""
        import io
        file_obj = io.BytesIO(audio_bytes)
        file_obj.name = "audio.webm"
        transcript = await self._client.audio.transcriptions.create(
            model="whisper-1",
            file=file_obj,
            language=language,
        )
        return transcript.text

    async def text_to_speech(self, text: str, voice_id: Optional[str] = None, speed: float = 1.0) -> bytes:
        """OpenAI TTS."""
        voice = voice_id or "alloy"
        resp = await self._client.audio.speech.create(
            model="tts-1",
            voice=voice,
            input=text,
            speed=speed,
        )
        return resp.content

    async def list_models(self) -> List[Dict[str, Any]]:
        return self.MODELS
