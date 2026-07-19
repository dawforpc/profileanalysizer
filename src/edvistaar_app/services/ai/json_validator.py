"""JSON response validation and repair."""
from __future__ import annotations

import json
import re
from collections.abc import Mapping
from typing import Any
from .base_provider import JsonObject, ResponseValidationError


class JsonValidator:
    """Converts LLM text responses into validated JSON objects."""

    def parse(self, content: str, schema: Mapping[str, type] | None = None) -> JsonObject:
        repaired = self._repair(content)
        try:
            value = json.loads(repaired)
        except json.JSONDecodeError as exc:
            raise ResponseValidationError(f"Response is not valid JSON: {exc.msg}") from exc
        if not isinstance(value, dict):
            raise ResponseValidationError("Response JSON must be an object.")
        if schema:
            self._validate_schema(value, schema)
        return value

    def _repair(self, content: str) -> str:
        text = content.strip()
        fenced = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL | re.IGNORECASE)
        if fenced:
            text = fenced.group(1).strip()
        start = text.find("{")
        end = text.rfind("}")
        if start >= 0 and end > start:
            text = text[start : end + 1]
        text = re.sub(r",\s*([}\]])", r"\1", text)
        text = text.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
        return text

    def _validate_schema(self, value: Mapping[str, Any], schema: Mapping[str, type]) -> None:
        for key, expected_type in schema.items():
            if key not in value:
                raise ResponseValidationError(f"Response JSON is missing required key '{key}'.")
            if not isinstance(value[key], expected_type):
                raise ResponseValidationError(f"Response key '{key}' must be {expected_type.__name__}.")
