"""Resource resolution for icons and packaged assets."""
from __future__ import annotations

from pathlib import Path
from PySide6.QtGui import QIcon


class ResourceManager:
    """Centralizes access to optional application resources."""

    def __init__(self) -> None:
        self._resource_dir = Path(__file__).resolve().parents[1] / "resources"

    @property
    def resource_dir(self) -> Path:
        return self._resource_dir

    def icon(self, name: str = "app.svg") -> QIcon:
        path = self._resource_dir / name
        return QIcon(str(path)) if path.exists() else QIcon()
