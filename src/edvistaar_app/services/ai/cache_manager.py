"""Optional local AI response cache."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any


class CacheManager:
    """Stores sanitized AI responses for identical requests with TTL expiration."""

    def __init__(self, cache_file: Path) -> None:
        self._cache_file = cache_file
        self._cache_file.parent.mkdir(parents=True, exist_ok=True)

    def key_for(self, payload: dict[str, Any]) -> str:
        canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def get(self, key: str, ttl_seconds: int) -> dict[str, Any] | None:
        data = self._read()
        entry = data.get(key)
        if not isinstance(entry, dict):
            return None
        created = float(entry.get("created", 0))
        if time.time() - created > ttl_seconds:
            data.pop(key, None); self._write(data); return None
        value = entry.get("value")
        return value if isinstance(value, dict) else None

    def set(self, key: str, value: dict[str, Any]) -> None:
        data = self._read(); data[key] = {"created": time.time(), "value": value}; self._write(data)

    def clear(self) -> None:
        self._write({})

    def _read(self) -> dict[str, Any]:
        if not self._cache_file.exists():
            return {}
        try:
            data = json.loads(self._cache_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
        return data if isinstance(data, dict) else {}

    def _write(self, data: dict[str, Any]) -> None:
        self._cache_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
