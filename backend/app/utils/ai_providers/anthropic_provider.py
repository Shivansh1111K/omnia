"""Anthropic Claude adapter — supports claude-3-haiku (free tier) and up."""
from __future__ import annotations
import time
from typing import Any, AsyncIterator, Dict, List, Optional
import anthropic
from app.utils.ai_providers.base import AIMessage, AIResponse, BaseAIProvider


class AnthropicProvider(BaseAIProvider):
    provider_name = "anthropic"
    default_model = "claude-3-haiku-20240307"   # best free-tier option

    MODELS = [
        {"id": "claude-3-haiku-20240307",   "name": "Claude 3 Haiku",   "context": 200000, "free": True},
        {"id": "claude-3-5-haiku-20241022", "name": "Claude 3.5 Haiku", "context": 200000, "free": False},
        {"id": "claude-3-5-sonnet-20241022","name": "Claude 3.5 Sonnet","context": 200000, "free": False},
        {"id": "claude-3-opus-20240229",    "name": "Claude 3 Opus",    "context": 200000, "free": False},
        {"id": "claude-sonnet-4-6",         "name": "Claude Sonnet 4.6","context": 200000, "free": False},
    ]

    def __init__(self, api_key: str, base_url: Optional[str] = None, **kwargs: Any):
        super().__init__(api_key, base_url)
        self._client = anthropic.AsyncAnthropic(
            api_key=api_key,
            **({"base_url": base_url} if base_url else {}),
        )

    def _build_messages(self, messages: List[AIMessage]) -> List[Dict[str, str]]:
        return [{"role": m.role, "content": m.content} for m in messages if m.role != "system"]

    def _get_system(self, messages: List[AIMessage], override: Optional[str]) -> Optional[str]:
        if override:
            return override
        for m in messages:
            if m.role == "system":
                return m.content
        return None

    async def chat(
        self,
        messages: List[AIMessage],
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> AIResponse:
        system = self._get_system(messages, system_prompt)
        api_msgs = self._build_messages(messages)
        params: Dict[str, Any] = dict(
            model=model or self.default_model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=api_msgs,
        )
        if system:
            params["system"] = system
        resp = await self._client.messages.create(**params)
        content = resp.content[0].text if resp.content else ""
        usage = resp.usage
        return AIResponse(
            content=content,
            model=resp.model,
            prompt_tokens=usage.input_tokens,
            completion_tokens=usage.output_tokens,
            total_tokens=usage.input_tokens + usage.output_tokens,
            raw=resp,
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
        system = self._get_system(messages, system_prompt)
        api_msgs = self._build_messages(messages)
        params: Dict[str, Any] = dict(
            model=model or self.default_model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=api_msgs,
        )
        if system:
            params["system"] = system
        async with self._client.messages.stream(**params) as stream:
            async for text in stream.text_stream:
                yield text

    async def test_connection(self) -> Dict[str, Any]:
        t0 = time.perf_counter()
        try:
            resp = await self._client.messages.create(
                model=self.default_model,
                max_tokens=10,
                messages=[{"role": "user", "content": "Say hi"}],
            )
            latency = int((time.perf_counter() - t0) * 1000)
            return {"success": True, "model": resp.model, "latency_ms": latency}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def list_models(self) -> List[Dict[str, Any]]:
        return self.MODELS
