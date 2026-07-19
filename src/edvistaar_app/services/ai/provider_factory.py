"""Factory for provider-independent AI provider creation."""
from __future__ import annotations

from edvistaar_app.providers.custom_provider import CustomProvider
from edvistaar_app.providers.deepseek_provider import DeepSeekProvider
from edvistaar_app.providers.ollama_provider import OllamaProvider
from edvistaar_app.providers.openai_provider import OpenAIProvider
from edvistaar_app.providers.openrouter_provider import OpenRouterProvider
from .base_provider import AISettings, BaseAIProvider


class ProviderFactory:
    """Creates provider classes from settings without leaking provider logic into the UI."""

    _providers: dict[str, type[BaseAIProvider]] = {
        "openai": OpenAIProvider,
        "deepseek": DeepSeekProvider,
        "openrouter": OpenRouterProvider,
        "ollama": OllamaProvider,
        "custom": CustomProvider,
        "qwen": CustomProvider,
    }

    @classmethod
    def create(cls, settings: AISettings) -> BaseAIProvider:
        provider_type = cls._providers.get(settings.provider.lower())
        if provider_type is None:
            names = ", ".join(sorted(cls._providers))
            raise ValueError(f"Unsupported AI provider '{settings.provider}'. Supported providers: {names}.")
        return provider_type(settings)

    @classmethod
    def provider_names(cls) -> tuple[str, ...]:
        return tuple(sorted(cls._providers))
