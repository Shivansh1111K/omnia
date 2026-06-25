"""
AI Provider Registry
====================
Auto-detects which AI provider an API key belongs to,
instantiates the right adapter, and routes requests.

Usage:
    provider = registry.get_provider(api_key="sk-ant-...")
    response = await provider.chat([AIMessage("user", "Hello!")])

OR via DB provider record:
    provider = registry.from_record(ai_provider_db_obj)
"""
from __future__ import annotations
import re
from typing import Dict, Optional, Type

from app.core.logging_config import logger
from app.utils.ai_providers.base import BaseAIProvider


# ─── Lazy imports to avoid crashing if a package isn't installed ──────────────

def _load_provider_classes() -> Dict[str, Type[BaseAIProvider]]:
    providers: Dict[str, Type[BaseAIProvider]] = {}
    try:
        from app.utils.ai_providers.anthropic_provider import AnthropicProvider
        providers["anthropic"] = AnthropicProvider
    except ImportError:
        logger.warning("anthropic package not installed")
    try:
        from app.utils.ai_providers.openai_provider import OpenAIProvider
        providers["openai"] = OpenAIProvider
    except ImportError:
        logger.warning("openai package not installed")
    try:
        from app.utils.ai_providers.other_providers import (
            GroqProvider, GeminiProvider, MistralProvider,
            TogetherProvider, PerplexityProvider, CohereProvider,
        )
        providers["groq"]       = GroqProvider
        providers["google"]     = GeminiProvider
        providers["mistral"]    = MistralProvider
        providers["together"]   = TogetherProvider
        providers["perplexity"] = PerplexityProvider
        providers["cohere"]     = CohereProvider
    except ImportError as e:
        logger.warning("Some provider packages not installed: {e}", e=e)
    return providers


_PROVIDER_CLASSES: Dict[str, Type[BaseAIProvider]] = {}


def _classes() -> Dict[str, Type[BaseAIProvider]]:
    global _PROVIDER_CLASSES
    if not _PROVIDER_CLASSES:
        _PROVIDER_CLASSES = _load_provider_classes()
    return _PROVIDER_CLASSES


# ─── Key detection rules (ordered — most specific first) ─────────────────────

_KEY_PATTERNS = [
    ("anthropic",   re.compile(r"^sk-ant-")),
    ("openai",      re.compile(r"^sk-(?!ant-)")),
    ("google",      re.compile(r"^AIza")),
    ("groq",        re.compile(r"^gsk_")),
    ("huggingface", re.compile(r"^hf_")),
    ("cohere",      re.compile(r"^[A-Za-z0-9]{40}$")),
    ("mistral",     re.compile(r"^[a-f0-9]{32}$")),
    ("together",    re.compile(r"^[a-f0-9]{64}$")),
    ("perplexity",  re.compile(r"^pplx-")),
]

_PROVIDER_DISPLAY = {
    "anthropic":   "Anthropic Claude",
    "openai":      "OpenAI",
    "google":      "Google Gemini",
    "groq":        "Groq",
    "huggingface": "Hugging Face",
    "cohere":      "Cohere",
    "mistral":     "Mistral AI",
    "together":    "Together AI",
    "perplexity":  "Perplexity AI",
}

_DEFAULT_MODELS = {
    "anthropic":   "claude-3-haiku-20240307",
    "openai":      "gpt-4o-mini",
    "google":      "gemini-1.5-flash",
    "groq":        "llama-3.1-70b-versatile",
    "huggingface": "mistralai/Mistral-7B-Instruct-v0.3",
    "cohere":      "command-r",
    "mistral":     "mistral-small-latest",
    "together":    "meta-llama/Llama-3-8b-chat-hf",
    "perplexity":  "llama-3.1-sonar-small-128k-online",
}


def detect_provider_type(api_key: str) -> Optional[str]:
    """
    Infer which AI provider an API key belongs to.
    Returns the provider name string or None if unknown.
    """
    key = api_key.strip()
    for name, pattern in _KEY_PATTERNS:
        if pattern.search(key):
            logger.debug("Detected provider '{name}' from key pattern", name=name)
            return name
    return None


def get_provider(
    api_key: str,
    provider_type: Optional[str] = None,
    base_url: Optional[str] = None,
) -> BaseAIProvider:
    """
    Return the right provider adapter for an API key.
    If provider_type is None, it is auto-detected from the key.
    """
    ptype = provider_type or detect_provider_type(api_key)
    if not ptype:
        raise ValueError(
            "Cannot auto-detect provider type from this API key. "
            "Please specify provider_type explicitly."
        )

    cls = _classes().get(ptype)
    if cls is None:
        raise ValueError(
            f"Provider '{ptype}' is not available. "
            f"Install the required package and restart."
        )

    return cls(api_key=api_key, base_url=base_url)


def get_default_model(provider_type: str) -> str:
    return _DEFAULT_MODELS.get(provider_type, "")


def get_provider_display_name(provider_type: str) -> str:
    return _PROVIDER_DISPLAY.get(provider_type, provider_type.title())


def list_supported_providers() -> list:
    return list(_PROVIDER_DISPLAY.keys())


def from_env(settings) -> Optional[BaseAIProvider]:
    """
    Build a provider from environment variables (no DB needed).
    Uses the first configured key found by priority.
    """
    priority = ["anthropic", "openai", "groq", "google", "mistral", "cohere", "together", "perplexity"]
    env_providers = settings.get_env_ai_providers()
    for name in priority:
        key = env_providers.get(name)
        if key:
            try:
                return get_provider(key, name)
            except Exception as e:
                logger.warning("Failed to init env provider {name}: {e}", name=name, e=e)
    return None
