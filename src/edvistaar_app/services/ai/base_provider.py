"""Abstract AI provider contract and shared data models."""
from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

JsonObject = dict[str, Any]
StreamCallback = Callable[[str], None]


class AIProviderError(RuntimeError):
    """Base class for provider errors with safe user-facing messages."""


class AuthenticationError(AIProviderError):
    """Raised when credentials are missing or rejected."""


class NetworkError(AIProviderError):
    """Raised when a provider cannot be reached."""


class RateLimitError(AIProviderError):
    """Raised when the provider rate limit is exceeded."""


class UnsupportedModelError(AIProviderError):
    """Raised when the selected model is not supported or unavailable."""


class ResponseValidationError(AIProviderError):
    """Raised when an AI response cannot be converted into valid JSON."""


class ProviderStatus(str, Enum):
    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"
    DEGRADED = "degraded"


@dataclass(frozen=True, slots=True)
class AISettings:
    provider: str = "openai"
    api_base_url: str = "https://api.openai.com/v1"
    api_key: str = ""
    model: str = "gpt-4o-mini"
    temperature: float = 0.2
    top_p: float = 1.0
    max_tokens: int = 1200
    timeout_seconds: int = 30
    retry_count: int = 2
    streaming_enabled: bool = False
    cache_enabled: bool = False
    cache_ttl_seconds: int = 3600


@dataclass(frozen=True, slots=True)
class ChatMessage:
    role: str
    content: str


@dataclass(frozen=True, slots=True)
class AIRequest:
    messages: tuple[ChatMessage, ...]
    model: str
    temperature: float
    top_p: float
    max_tokens: int
    timeout_seconds: int
    response_schema: Mapping[str, type] | None = None
    stream: bool = False


@dataclass(frozen=True, slots=True)
class TokenEstimate:
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    estimated_cost_usd: float
    limit_warning: str | None = None


@dataclass(frozen=True, slots=True)
class AIResponse:
    content: str
    data: JsonObject
    provider: str
    model: str
    latency_ms: int
    tokens: TokenEstimate
    cached: bool = False


@dataclass(frozen=True, slots=True)
class HealthCheckResult:
    provider: str
    status: ProviderStatus
    latency_ms: int
    message: str
    model_available: bool


@dataclass(slots=True)
class StreamControl:
    cancelled: bool = False

    def cancel(self) -> None:
        self.cancelled = True


class BaseAIProvider(ABC):
    """Abstract interface every provider must implement."""

    def __init__(self, settings: AISettings) -> None:
        self.settings = settings

    @abstractmethod
    def connect(self) -> None: ...

    @abstractmethod
    def chat(self, request: AIRequest) -> str: ...

    @abstractmethod
    def stream(self, request: AIRequest, on_delta: StreamCallback, control: StreamControl) -> str: ...

    @abstractmethod
    def health_check(self) -> HealthCheckResult: ...

    @abstractmethod
    def estimate_cost(self, prompt_tokens: int, completion_tokens: int, model: str) -> float: ...

    @abstractmethod
    def estimate_tokens(self, messages: Iterable[ChatMessage], completion_hint: int) -> TokenEstimate: ...

    @abstractmethod
    def validate_response(self, content: str, schema: Mapping[str, type] | None = None) -> JsonObject: ...

    @abstractmethod
    def provider_name(self) -> str: ...

    @abstractmethod
    def supported_models(self) -> tuple[str, ...]: ...
