"""Custom OpenAI-compatible provider for Qwen and other endpoints."""
from __future__ import annotations
from edvistaar_app.providers.openai_provider import OpenAIProvider

class CustomProvider(OpenAIProvider):
    DEFAULT_MODELS = ("qwen-plus", "qwen-max", "custom-model")
    def provider_name(self) -> str:
        return "custom"
