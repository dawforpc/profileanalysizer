"""Provider-neutral token and cost estimation."""
from __future__ import annotations

from collections.abc import Iterable
from .base_provider import ChatMessage, TokenEstimate


class TokenEstimator:
    """Approximate tokenizer suitable for warnings and budgeting."""

    MODEL_LIMITS = {"gpt-4o-mini": 128000, "deepseek-chat": 64000, "openrouter/auto": 128000, "llama3.1": 128000, "qwen-plus": 128000}
    INPUT_PRICE_PER_1K = {"default": 0.0005}
    OUTPUT_PRICE_PER_1K = {"default": 0.0015}

    def estimate(self, messages: Iterable[ChatMessage], completion_hint: int, model: str) -> TokenEstimate:
        prompt_chars = sum(len(message.content) + len(message.role) for message in messages)
        prompt_tokens = max(1, prompt_chars // 4)
        completion_tokens = max(1, completion_hint)
        total = prompt_tokens + completion_tokens
        limit = self.MODEL_LIMITS.get(model, 32000)
        warning = f"Estimated token count {total} exceeds model limit {limit}." if total > limit else None
        cost = (prompt_tokens / 1000 * self.INPUT_PRICE_PER_1K["default"]) + (completion_tokens / 1000 * self.OUTPUT_PRICE_PER_1K["default"])
        return TokenEstimate(prompt_tokens, completion_tokens, total, round(cost, 6), warning)
