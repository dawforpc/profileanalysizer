"""Unified AI client used by the UI and future features."""
from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Any
from .base_provider import AIRequest, AIResponse, AISettings, ChatMessage, HealthCheckResult, StreamCallback, StreamControl
from .cache_manager import CacheManager
from .conversation_manager import ConversationManager
from .prompt_loader import PromptLoader
from .provider_factory import ProviderFactory
from .provider_health import ProviderHealthMonitor
from .response_parser import ResponseParser


class AIClient:
    """Provider-independent AI façade. UI callers use analyze only."""

    def __init__(self, settings: AISettings, data_dir: Path, logger: logging.Logger | None = None) -> None:
        self._settings = settings
        self._logger = logger or logging.getLogger("edvistaar_app.ai")
        self._provider = ProviderFactory.create(settings)
        self._parser = ResponseParser()
        self._prompts = PromptLoader()
        self._cache = CacheManager(data_dir / "ai_cache.json")
        self._conversation = ConversationManager(data_dir / "conversation.json")
        self._health = ProviderHealthMonitor()

    def analyze(self, prompt_name: str, variables: dict[str, object], response_schema: dict[str, type] | None = None, on_delta: StreamCallback | None = None, control: StreamControl | None = None) -> AIResponse:
        system_prompt = self._prompts.load("system", {})
        user_prompt = self._prompts.load(prompt_name, variables)
        messages = (ChatMessage("system", system_prompt), ChatMessage("user", user_prompt))
        request = AIRequest(messages, self._settings.model, self._settings.temperature, self._settings.top_p, self._settings.max_tokens, self._settings.timeout_seconds, response_schema, self._settings.streaming_enabled)
        cache_key = self._cache.key_for({"provider": self._settings.provider, "model": self._settings.model, "messages": [{"role": m.role, "content": m.content} for m in messages], "schema": sorted((response_schema or {}).keys())})
        if self._settings.cache_enabled:
            cached = self._cache.get(cache_key, self._settings.cache_ttl_seconds)
            if cached:
                tokens = self._provider.estimate_tokens(messages, self._settings.max_tokens)
                return AIResponse(str(cached["content"]), dict(cached["data"]), self._provider.provider_name(), self._settings.model, int(cached.get("latency_ms", 0)), tokens, True)
        content, latency_ms = self._execute_with_retries(request, on_delta, control or StreamControl())
        data = self._parser.parse_json(content, response_schema)
        tokens = self._provider.estimate_tokens(messages, self._settings.max_tokens)
        response = AIResponse(content, data, self._provider.provider_name(), self._settings.model, latency_ms, tokens, False)
        if self._settings.cache_enabled:
            self._cache.set(cache_key, {"content": content, "data": data, "latency_ms": response.latency_ms})
        self._logger.info("AI request completed provider=%s model=%s tokens=%s cost=%s", response.provider, response.model, tokens.total_tokens, tokens.estimated_cost_usd)
        return response

    def test_connection(self) -> HealthCheckResult:
        result = self._provider.health_check()
        self._health.record(result)
        self._logger.info("AI health provider=%s status=%s latency_ms=%s", result.provider, result.status.value, result.latency_ms)
        return result

    def _execute_with_retries(self, request: AIRequest, on_delta: StreamCallback | None, control: StreamControl) -> tuple[str, int]:
        last_error: Exception | None = None
        for attempt in range(self._settings.retry_count + 1):
            started = time.perf_counter()
            try:
                content = self._provider.stream(request, on_delta or (lambda _: None), control) if request.stream else self._provider.chat(request)
                latency_ms = int((time.perf_counter() - started) * 1000)
                self._logger.info("AI latency_ms=%s attempt=%s", latency_ms, attempt + 1)
                return content, latency_ms
            except Exception as exc:
                last_error = exc
                self._logger.warning("AI request retry=%s error=%s", attempt, exc.__class__.__name__)
        assert last_error is not None
        raise last_error
