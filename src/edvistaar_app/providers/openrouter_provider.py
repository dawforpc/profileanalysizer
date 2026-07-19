"""OpenRouter provider."""
from __future__ import annotations
from edvistaar_app.providers.openai_provider import OpenAIProvider

class OpenRouterProvider(OpenAIProvider):
    DEFAULT_MODELS = ("openrouter/auto", "anthropic/claude-3.5-sonnet", "meta-llama/llama-3.1-70b-instruct")
    def provider_name(self) -> str:
        return "openrouter"
