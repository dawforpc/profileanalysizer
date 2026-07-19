"""Startup validation checks."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sqlite3


@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    message: str


class StartupValidator:
    """Validates writable paths and SQLite availability before UI startup."""

    def __init__(self, data_dir: Path, database_file: Path) -> None:
        self._data_dir = data_dir
        self._database_file = database_file

    def validate(self) -> ValidationResult:
        self._data_dir.mkdir(parents=True, exist_ok=True)
        probe = self._data_dir / ".write_test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
        with sqlite3.connect(self._database_file) as connection:
            connection.execute("SELECT 1")
        return ValidationResult(True, "Startup validation completed successfully.")
