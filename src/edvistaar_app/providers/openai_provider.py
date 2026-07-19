"""OpenAI-compatible HTTP provider implementation."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from collections.abc import Iterable, Mapping
from typing import Any
from edvistaar_app.services.ai.base_provider import AIRequest, AISettings, AuthenticationError, BaseAIProvider, ChatMessage, HealthCheckResult, NetworkError, ProviderStatus, RateLimitError, StreamControl, StreamCallback, TokenEstimate, UnsupportedModelError
from edvistaar_app.services.ai.json_validator import JsonValidator
from edvistaar_app.services.ai.token_estimator import TokenEstimator


class OpenAIProvider(BaseAIProvider):
    """Provider for OpenAI-compatible chat completion APIs."""

    DEFAULT_MODELS = ("gpt-4o-mini", "gpt-4o", "gpt-4.1-mini")

    def __init__(self, settings: AISettings) -> None:
        super().__init__(settings)
        self._validator = JsonValidator()
        self._estimator = TokenEstimator()

    def connect(self) -> None:
        if not self.settings.api_key and self.provider_name() != "ollama":
            raise AuthenticationError("API key is required for this provider.")
        if not self.settings.api_base_url.startswith(("http://", "https://")):
            raise NetworkError("API base URL must start with http:// or https://.")

    def chat(self, request: AIRequest) -> str:
        self.connect()
        payload = self._payload(request, stream=False)
        return self._post_json("/chat/completions", payload, request.timeout_seconds)["choices"][0]["message"]["content"]

    def stream(self, request: AIRequest, on_delta: StreamCallback, control: StreamControl) -> str:
        self.connect()
        payload = self._payload(request, stream=True)
        chunks: list[str] = []
        http_request = self._request("/chat/completions", payload)
        try:
            with urllib.request.urlopen(http_request, timeout=request.timeout_seconds) as response:
                for raw_line in response:
                    if control.cancelled:
                        break
                    line = raw_line.decode("utf-8", errors="ignore").strip()
                    if not line.startswith("data:"):
                        continue
                    data = line.removeprefix("data:").strip()
                    if data == "[DONE]":
                        break
                    delta = json.loads(data)["choices"][0].get("delta", {}).get("content", "")
                    if delta:
                        chunks.append(delta); on_delta(delta)
        except urllib.error.HTTPError as exc:
            self._raise_http_error(exc)
        except urllib.error.URLError as exc:
            raise NetworkError(f"Network failure: {exc.reason}") from exc
        return "".join(chunks)

    def health_check(self) -> HealthCheckResult:
        start = time.perf_counter()
        try:
            self.connect()
            model_available = self._model_available()
            if not model_available:
                raise UnsupportedModelError("Selected model is not available for this provider.")
            request = AIRequest((ChatMessage("user", "Return {\"ok\": true}."),), self.settings.model, 0.0, 1.0, 20, self.settings.timeout_seconds)
            self.chat(request)
            latency = int((time.perf_counter() - start) * 1000)
            return HealthCheckResult(self.provider_name(), ProviderStatus.AVAILABLE, latency, "Connection successful.", model_available)
        except Exception as exc:
            latency = int((time.perf_counter() - start) * 1000)
            return HealthCheckResult(self.provider_name(), ProviderStatus.UNAVAILABLE, latency, str(exc), False)

    def estimate_cost(self, prompt_tokens: int, completion_tokens: int, model: str) -> float:
        return self._estimator.estimate([], completion_tokens, model).estimated_cost_usd + round(prompt_tokens / 1000 * 0.0005, 6)

    def estimate_tokens(self, messages: Iterable[ChatMessage], completion_hint: int) -> TokenEstimate:
        return self._estimator.estimate(messages, completion_hint, self.settings.model)

    def validate_response(self, content: str, schema: Mapping[str, type] | None = None) -> dict[str, Any]:
        return self._validator.parse(content, schema)

    def provider_name(self) -> str:
        return "openai"

    def supported_models(self) -> tuple[str, ...]:
        return self.DEFAULT_MODELS

    def _payload(self, request: AIRequest, stream: bool) -> dict[str, Any]:
        return {"model": request.model, "messages": [{"role": m.role, "content": m.content} for m in request.messages], "temperature": request.temperature, "top_p": request.top_p, "max_tokens": request.max_tokens, "stream": stream}

    def _model_available(self) -> bool:
        if self.settings.model in self.supported_models():
            return True
        try:
            payload = self._get_json("/models", self.settings.timeout_seconds)
        except NetworkError:
            return bool(self.settings.model)
        models = payload.get("data", [])
        return any(isinstance(item, dict) and item.get("id") == self.settings.model for item in models)

    def _request(self, path: str, payload: dict[str, Any]) -> urllib.request.Request:
        url = self.settings.api_base_url.rstrip("/") + path
        headers = {"Content-Type": "application/json"}
        if self.settings.api_key:
            headers["Authorization"] = f"Bearer {self.settings.api_key}"
        return urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")

    def _post_json(self, path: str, payload: dict[str, Any], timeout: int) -> dict[str, Any]:
        try:
            with urllib.request.urlopen(self._request(path, payload), timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            self._raise_http_error(exc)
        except urllib.error.URLError as exc:
            raise NetworkError(f"Network failure: {exc.reason}") from exc
        raise NetworkError("Provider returned no response.")

    def _get_json(self, path: str, timeout: int) -> dict[str, Any]:
        url = self.settings.api_base_url.rstrip("/") + path
        headers = {"Content-Type": "application/json"}
        if self.settings.api_key:
            headers["Authorization"] = f"Bearer {self.settings.api_key}"
        request = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            self._raise_http_error(exc)
        except urllib.error.URLError as exc:
            raise NetworkError(f"Network failure: {exc.reason}") from exc
        raise NetworkError("Provider returned no response.")

    def _raise_http_error(self, exc: urllib.error.HTTPError) -> None:
        if exc.code in {401, 403}:
            raise AuthenticationError("Authentication failed. Check the API key.") from exc
        if exc.code == 404:
            raise UnsupportedModelError("Provider endpoint or model was not found.") from exc
        if exc.code == 429:
            raise RateLimitError("Provider rate limit exceeded.") from exc
        raise NetworkError(f"Provider HTTP error {exc.code}.") from exc
