"""Application configuration management."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json
from edvistaar_app.services.ai.base_provider import AISettings

APP_NAME = "Edvistaar AI Sales Intelligence Assistant"
ORG_NAME = "Edvistaar"


@dataclass(frozen=True)
class AppPaths:
    """Resolved application paths."""

    app_dir: Path
    data_dir: Path
    config_file: Path
    log_file: Path
    database_file: Path


@dataclass(slots=True)
class AppConfig:
    """Persisted user-facing application settings."""

    theme: str = "dark"
    window_width: int = 1280
    window_height: int = 820
    ai: AISettings = AISettings()


class ConfigManager:
    """Loads, validates, and persists application configuration."""

    def __init__(self, base_dir: Path | None = None) -> None:
        root = base_dir or Path.home() / "AppData" / "Local" / "EdvistaarAssistant"
        self.paths = AppPaths(
            app_dir=root,
            data_dir=root / "data",
            config_file=root / "config.json",
            log_file=root / "logs" / "app.log",
            database_file=root / "data" / "edvistaar.db",
        )
        self._config = AppConfig()

    @property
    def config(self) -> AppConfig:
        return self._config

    def ensure_directories(self) -> None:
        self.paths.data_dir.mkdir(parents=True, exist_ok=True)
        self.paths.log_file.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> AppConfig:
        self.ensure_directories()
        if not self.paths.config_file.exists():
            self.save()
            return self._config
        data = json.loads(self.paths.config_file.read_text(encoding="utf-8"))
        theme = str(data.get("theme", "dark"))
        if theme not in {"dark", "light"}:
            theme = "dark"
        ai_data = data.get("ai", {}) if isinstance(data.get("ai", {}), dict) else {}
        self._config = AppConfig(
            theme=theme,
            window_width=max(960, int(data.get("window_width", 1280))),
            window_height=max(640, int(data.get("window_height", 820))),
            ai=AISettings(
                provider=str(ai_data.get("provider", "openai")),
                api_base_url=str(ai_data.get("api_base_url", "https://api.openai.com/v1")),
                api_key=str(ai_data.get("api_key", "")),
                model=str(ai_data.get("model", "gpt-4o-mini")),
                temperature=float(ai_data.get("temperature", 0.2)),
                top_p=float(ai_data.get("top_p", 1.0)),
                max_tokens=max(1, int(ai_data.get("max_tokens", 1200))),
                timeout_seconds=max(1, int(ai_data.get("timeout_seconds", 30))),
                retry_count=max(0, int(ai_data.get("retry_count", 2))),
                streaming_enabled=bool(ai_data.get("streaming_enabled", False)),
                cache_enabled=bool(ai_data.get("cache_enabled", False)),
                cache_ttl_seconds=max(1, int(ai_data.get("cache_ttl_seconds", 3600))),
            ),
        )
        return self._config

    def save(self) -> None:
        self.ensure_directories()
        payload = {
            "theme": self._config.theme,
            "window_width": self._config.window_width,
            "window_height": self._config.window_height,
            "ai": {
                "provider": self._config.ai.provider,
                "api_base_url": self._config.ai.api_base_url,
                "api_key": self._config.ai.api_key,
                "model": self._config.ai.model,
                "temperature": self._config.ai.temperature,
                "top_p": self._config.ai.top_p,
                "max_tokens": self._config.ai.max_tokens,
                "timeout_seconds": self._config.ai.timeout_seconds,
                "retry_count": self._config.ai.retry_count,
                "streaming_enabled": self._config.ai.streaming_enabled,
                "cache_enabled": self._config.ai.cache_enabled,
                "cache_ttl_seconds": self._config.ai.cache_ttl_seconds,
            },
        }
        self.paths.config_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def set_theme(self, theme: str) -> None:
        if theme not in {"dark", "light"}:
            raise ValueError("Theme must be 'dark' or 'light'.")
        self._config.theme = theme
        self.save()

    def set_ai_settings(self, settings: AISettings) -> None:
        """Persist AI provider settings without logging secret values."""
        self._config.ai = settings
        self.save()
