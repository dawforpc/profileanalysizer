"""AI response parser."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any
from .base_provider import JsonObject
from .json_validator import JsonValidator


class ResponseParser:
    """Parses provider text into structured JSON."""

    def __init__(self, validator: JsonValidator | None = None) -> None:
        self._validator = validator or JsonValidator()

    def parse_json(self, content: str, schema: Mapping[str, type] | None = None) -> JsonObject:
        return self._validator.parse(content, schema)
