"""Ollama local provider."""
from __future__ import annotations
import json
from typing import Any
from edvistaar_app.providers.openai_provider import OpenAIProvider
from edvistaar_app.services.ai.base_provider import AIRequest

class OllamaProvider(OpenAIProvider):
    DEFAULT_MODELS = ("llama3.1", "mistral", "qwen2.5")
    def connect(self) -> None:
        if not self.settings.api_base_url.startswith(("http://", "https://")):
            from edvistaar_app.services.ai.base_provider import NetworkError
            raise NetworkError("Ollama URL must start with http:// or https://.")
    def provider_name(self) -> str:
        return "ollama"
    def _payload(self, request: AIRequest, stream: bool) -> dict[str, Any]:
        return {"model": request.model, "messages": [{"role": m.role, "content": m.content} for m in request.messages], "options": {"temperature": request.temperature, "top_p": request.top_p, "num_predict": request.max_tokens}, "stream": stream}
    def chat(self, request: AIRequest) -> str:
        self.connect()
        return self._post_json("/api/chat", self._payload(request, stream=False), request.timeout_seconds)["message"]["content"]
    def _request(self, path: str, payload: dict[str, Any]):
        import urllib.request
        return urllib.request.Request(self.settings.api_base_url.rstrip("/") + path, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
