from __future__ import annotations

import os

from codie.ai.anthropic_provider import AnthropicProvider
from codie.ai.base import AIProvider
from codie.ai.gemini_provider import GeminiProvider
from codie.ai.local_provider import LocalProvider
from codie.ai.openai_provider import OpenAIProvider
from codie.ai.openrouter_provider import OpenRouterProvider
from codie.config import AppConfig

PROVIDERS: dict[str, type[AIProvider]] = {
    "local": LocalProvider,
    "openai": OpenAIProvider,
    "anthropic": AnthropicProvider,
    "gemini": GeminiProvider,
    "openrouter": OpenRouterProvider,
}

ENV_KEYS = {
    "openai": "CODIE_OPENAI_API_KEY",
    "anthropic": "CODIE_ANTHROPIC_API_KEY",
    "gemini": "CODIE_GEMINI_API_KEY",
    "openrouter": "CODIE_OPENROUTER_API_KEY",
}


def get_provider(config: AppConfig) -> AIProvider:
    provider_name = config.default_provider
    provider_cfg = config.providers.get(provider_name) or config.providers["local"]
    provider_cls = PROVIDERS.get(provider_cfg.provider, LocalProvider)
    key = os.getenv(ENV_KEYS.get(provider_cfg.provider, ""), "")
    return provider_cls(model=provider_cfg.model, api_key=key or None)
