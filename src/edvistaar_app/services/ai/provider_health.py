"""Provider health metrics."""
from __future__ import annotations

from dataclasses import dataclass
from .base_provider import HealthCheckResult, ProviderStatus


@dataclass(slots=True)
class ProviderMetrics:
    provider: str
    successes: int = 0
    failures: int = 0
    total_latency_ms: int = 0
    status: ProviderStatus = ProviderStatus.UNAVAILABLE

    @property
    def success_rate(self) -> float:
        total = self.successes + self.failures
        return 0.0 if total == 0 else self.successes / total

    @property
    def average_response_ms(self) -> int:
        return 0 if self.successes == 0 else self.total_latency_ms // self.successes


class ProviderHealthMonitor:
    """Tracks latency, failures, success rate, and current provider status."""

    def __init__(self) -> None:
        self._metrics: dict[str, ProviderMetrics] = {}

    def record(self, result: HealthCheckResult) -> ProviderMetrics:
        metrics = self._metrics.setdefault(result.provider, ProviderMetrics(result.provider))
        metrics.status = result.status
        if result.status == ProviderStatus.AVAILABLE:
            metrics.successes += 1; metrics.total_latency_ms += result.latency_ms
        else:
            metrics.failures += 1
        return metrics

    def metrics_for(self, provider: str) -> ProviderMetrics:
        return self._metrics.setdefault(provider, ProviderMetrics(provider))
