"""Google Gemini, Groq, Mistral, Cohere, Together AI, Perplexity adapters."""
from __future__ import annotations
import time
from typing import Any, AsyncIterator, Dict, List, Optional
import httpx
from app.utils.ai_providers.base import AIMessage, AIResponse, BaseAIProvider


# ─── Groq ─────────────────────────────────────────────────────────────────────

class GroqProvider(BaseAIProvider):
    provider_name = "groq"
    default_model = "llama-3.1-70b-versatile"

    MODELS = [
        {"id": "llama-3.1-70b-versatile", "name": "Llama 3.1 70B",    "context": 131072, "free": True},
        {"id": "llama-3.1-8b-instant",    "name": "Llama 3.1 8B",     "context": 131072, "free": True},
        {"id": "mixtral-8x7b-32768",      "name": "Mixtral 8x7B",     "context": 32768,  "free": True},
        {"id": "gemma2-9b-it",            "name": "Gemma 2 9B",       "context": 8192,   "free": True},
        {"id": "llama-3.2-90b-text-preview","name":"Llama 3.2 90B",   "context": 131072, "free": True},
    ]

    def __init__(self, api_key: str, base_url: Optional[str] = None, **kwargs: Any):
        super().__init__(api_key, base_url)
        from groq import AsyncGroq
        self._client = AsyncGroq(api_key=api_key)

    def _build(self, messages: List[AIMessage], system_prompt: Optional[str]) -> List[Dict]:
        result = []
        if system_prompt:
            result.append({"role": "system", "content": system_prompt})
        for m in messages:
            result.append({"role": m.role, "content": m.content})
        return result

    async def chat(self, messages, model=None, system_prompt=None, temperature=0.7, max_tokens=2048, **kwargs) -> AIResponse:
        resp = await self._client.chat.completions.create(
            model=model or self.default_model,
            messages=self._build(messages, system_prompt),
            temperature=temperature, max_tokens=max_tokens,
        )
        usage = resp.usage
        return AIResponse(
            content=resp.choices[0].message.content or "",
            model=resp.model,
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            total_tokens=usage.total_tokens if usage else 0,
        )

    async def stream_chat(self, messages, model=None, system_prompt=None, temperature=0.7, max_tokens=2048, **kwargs) -> AsyncIterator[str]:
        stream = await self._client.chat.completions.create(
            model=model or self.default_model,
            messages=self._build(messages, system_prompt),
            temperature=temperature, max_tokens=max_tokens, stream=True,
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
                messages=[{"role": "user", "content": "Hi"}], max_tokens=5,
            )
            return {"success": True, "model": resp.model, "latency_ms": int((time.perf_counter()-t0)*1000)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def list_models(self) -> List[Dict[str, Any]]:
        return self.MODELS


# ─── Google Gemini ─────────────────────────────────────────────────────────────

class GeminiProvider(BaseAIProvider):
    provider_name = "google"
    default_model = "gemini-1.5-flash"

    MODELS = [
        {"id": "gemini-1.5-flash",     "name": "Gemini 1.5 Flash",   "context": 1000000, "free": True,  "vision": True},
        {"id": "gemini-1.5-pro",       "name": "Gemini 1.5 Pro",     "context": 2000000, "free": False, "vision": True},
        {"id": "gemini-2.0-flash-exp", "name": "Gemini 2.0 Flash",   "context": 1000000, "free": True,  "vision": True},
    ]

    def __init__(self, api_key: str, base_url: Optional[str] = None, **kwargs: Any):
        super().__init__(api_key, base_url)
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        self._genai = genai

    async def chat(self, messages, model=None, system_prompt=None, temperature=0.7, max_tokens=2048, **kwargs) -> AIResponse:
        import asyncio
        mdl = self._genai.GenerativeModel(
            model_name=model or self.default_model,
            system_instruction=system_prompt,
            generation_config=self._genai.GenerationConfig(temperature=temperature, max_output_tokens=max_tokens),
        )
        history = []
        user_msg = messages[-1].content if messages else ""
        for m in messages[:-1]:
            role = "user" if m.role == "user" else "model"
            history.append({"role": role, "parts": [m.content]})
        chat = mdl.start_chat(history=history)
        resp = await asyncio.to_thread(chat.send_message, user_msg)
        text = resp.text
        usage = getattr(resp, "usage_metadata", None)
        pt = getattr(usage, "prompt_token_count", 0) or 0
        ct = getattr(usage, "candidates_token_count", 0) or 0
        return AIResponse(content=text, model=model or self.default_model,
                          prompt_tokens=pt, completion_tokens=ct, total_tokens=pt+ct)

    async def stream_chat(self, messages, model=None, system_prompt=None, temperature=0.7, max_tokens=2048, **kwargs) -> AsyncIterator[str]:
        import asyncio
        mdl = self._genai.GenerativeModel(
            model_name=model or self.default_model,
            system_instruction=system_prompt,
            generation_config=self._genai.GenerationConfig(temperature=temperature, max_output_tokens=max_tokens),
        )
        user_msg = messages[-1].content if messages else ""
        def _gen():
            return mdl.generate_content(user_msg, stream=True)
        stream = await asyncio.to_thread(_gen)
        for chunk in stream:
            if chunk.text:
                yield chunk.text

    async def test_connection(self) -> Dict[str, Any]:
        t0 = time.perf_counter()
        try:
            result = await self.chat([AIMessage("user", "Hi")], max_tokens=10)
            return {"success": True, "model": result.model, "latency_ms": int((time.perf_counter()-t0)*1000)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def list_models(self) -> List[Dict[str, Any]]:
        return self.MODELS


# ─── Generic OpenAI-compatible (Mistral, Together, Perplexity) ─────────────────

class OpenAICompatibleProvider(BaseAIProvider):
    """Works with any OpenAI-compatible REST endpoint."""

    PROVIDER_DEFAULTS = {
        "mistral":    {"url": "https://api.mistral.ai/v1",      "model": "mistral-small-latest"},
        "together":   {"url": "https://api.together.xyz/v1",    "model": "meta-llama/Llama-3-8b-chat-hf"},
        "perplexity": {"url": "https://api.perplexity.ai",      "model": "llama-3.1-sonar-small-128k-online"},
        "cohere":     {"url": "https://api.cohere.ai/compatibility/v1", "model": "command-r"},
    }

    def __init__(self, api_key: str, base_url: Optional[str] = None, **kwargs: Any):
        super().__init__(api_key, base_url)
        from openai import AsyncOpenAI
        defaults = self.PROVIDER_DEFAULTS.get(self.provider_name, {})
        self._client = AsyncOpenAI(
            api_key=api_key,
            base_url=base_url or defaults.get("url", ""),
        )
        if not self.default_model:
            self.default_model = defaults.get("model", "")

    def _build(self, messages: List[AIMessage], system_prompt: Optional[str]) -> List[Dict]:
        result = []
        if system_prompt:
            result.append({"role": "system", "content": system_prompt})
        for m in messages:
            result.append({"role": m.role, "content": m.content})
        return result

    async def chat(self, messages, model=None, system_prompt=None, temperature=0.7, max_tokens=2048, **kwargs) -> AIResponse:
        resp = await self._client.chat.completions.create(
            model=model or self.default_model,
            messages=self._build(messages, system_prompt),
            temperature=temperature, max_tokens=max_tokens,
        )
        usage = resp.usage
        return AIResponse(
            content=resp.choices[0].message.content or "",
            model=resp.model,
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            total_tokens=usage.total_tokens if usage else 0,
        )

    async def stream_chat(self, messages, model=None, system_prompt=None, temperature=0.7, max_tokens=2048, **kwargs) -> AsyncIterator[str]:
        stream = await self._client.chat.completions.create(
            model=model or self.default_model,
            messages=self._build(messages, system_prompt),
            temperature=temperature, max_tokens=max_tokens, stream=True,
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
                messages=[{"role": "user", "content": "Hi"}], max_tokens=5,
            )
            return {"success": True, "model": resp.model, "latency_ms": int((time.perf_counter()-t0)*1000)}
        except Exception as e:
            return {"success": False, "error": str(e)}


class MistralProvider(OpenAICompatibleProvider):
    provider_name = "mistral"
    default_model = "mistral-small-latest"
    MODELS = [
        {"id": "mistral-small-latest", "name": "Mistral Small", "context": 32000, "free": True},
        {"id": "mistral-large-latest", "name": "Mistral Large", "context": 128000, "free": False},
        {"id": "open-mixtral-8x22b",   "name": "Mixtral 8x22B", "context": 64000, "free": False},
    ]

class TogetherProvider(OpenAICompatibleProvider):
    provider_name = "together"
    default_model = "meta-llama/Llama-3-8b-chat-hf"
    MODELS = [
        {"id": "meta-llama/Llama-3-8b-chat-hf",     "name": "Llama 3 8B",  "context": 8192, "free": True},
        {"id": "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo", "name": "Llama 3.1 70B", "context": 131072, "free": False},
    ]

class PerplexityProvider(OpenAICompatibleProvider):
    provider_name = "perplexity"
    default_model = "llama-3.1-sonar-small-128k-online"
    MODELS = [
        {"id": "llama-3.1-sonar-small-128k-online", "name": "Sonar Small Online", "context": 127072, "free": True},
        {"id": "llama-3.1-sonar-large-128k-online", "name": "Sonar Large Online", "context": 127072, "free": False},
    ]

class CohereProvider(OpenAICompatibleProvider):
    provider_name = "cohere"
    default_model = "command-r"
    MODELS = [
        {"id": "command-r",       "name": "Command R",       "context": 128000, "free": True},
        {"id": "command-r-plus",  "name": "Command R+",      "context": 128000, "free": False},
    ]
