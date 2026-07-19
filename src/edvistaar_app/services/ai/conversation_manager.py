"""Conversation state management."""
from __future__ import annotations

import json
from pathlib import Path
from .base_provider import ChatMessage


class ConversationManager:
    """Maintains temporary or persistent chat history."""

    def __init__(self, storage_file: Path | None = None) -> None:
        self._storage_file = storage_file
        self._messages: list[ChatMessage] = []
        if storage_file and storage_file.exists():
            self._load()

    @property
    def messages(self) -> tuple[ChatMessage, ...]:
        return tuple(self._messages)

    def set_system_prompt(self, content: str) -> None:
        self._messages = [m for m in self._messages if m.role != "system"]
        self._messages.insert(0, ChatMessage("system", content)); self._save()

    def add_user(self, content: str) -> None:
        self._messages.append(ChatMessage("user", content)); self._save()

    def add_assistant(self, content: str) -> None:
        self._messages.append(ChatMessage("assistant", content)); self._save()

    def reset(self) -> None:
        self._messages.clear(); self._save()

    def temporary(self, user_content: str, system_prompt: str | None = None) -> tuple[ChatMessage, ...]:
        messages: list[ChatMessage] = []
        if system_prompt:
            messages.append(ChatMessage("system", system_prompt))
        messages.append(ChatMessage("user", user_content))
        return tuple(messages)

    def _load(self) -> None:
        assert self._storage_file is not None
        values = json.loads(self._storage_file.read_text(encoding="utf-8"))
        self._messages = [ChatMessage(str(v["role"]), str(v["content"])) for v in values if isinstance(v, dict) and "role" in v and "content" in v]

    def _save(self) -> None:
        if self._storage_file is None:
            return
        self._storage_file.parent.mkdir(parents=True, exist_ok=True)
        payload = [{"role": m.role, "content": m.content} for m in self._messages]
        self._storage_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")
