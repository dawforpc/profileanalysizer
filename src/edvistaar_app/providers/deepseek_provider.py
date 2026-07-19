"""DeepSeek provider."""
from __future__ import annotations
from edvistaar_app.providers.openai_provider import OpenAIProvider

class DeepSeekProvider(OpenAIProvider):
    DEFAULT_MODELS = ("deepseek-chat", "deepseek-reasoner")
    def provider_name(self) -> str:
        return "deepseek"
