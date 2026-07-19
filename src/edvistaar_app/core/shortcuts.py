"""Keyboard shortcut registration."""
from __future__ import annotations

from collections.abc import Callable
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QWidget


class ShortcutManager:
    """Owns shortcuts so they live as long as the parent widget."""

    def __init__(self, parent: QWidget) -> None:
        self._parent = parent
        self._shortcuts: list[QShortcut] = []

    def register(self, sequence: str, callback: Callable[[], None]) -> None:
        shortcut = QShortcut(QKeySequence(sequence), self._parent)
        shortcut.activated.connect(callback)
        self._shortcuts.append(shortcut)
