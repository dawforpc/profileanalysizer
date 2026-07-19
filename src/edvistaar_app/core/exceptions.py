"""Global exception handling."""
from __future__ import annotations

import logging
import sys
from types import TracebackType
from PySide6.QtWidgets import QMessageBox


class ExceptionHandler:
    """Installs a global exception hook that logs and reports fatal errors."""

    def __init__(self, logger: logging.Logger) -> None:
        self._logger = logger

    def install(self) -> None:
        sys.excepthook = self.handle_exception

    def handle_exception(
        self,
        exc_type: type[BaseException],
        exc_value: BaseException,
        traceback: TracebackType | None,
    ) -> None:
        self._logger.exception("Unhandled exception", exc_info=(exc_type, exc_value, traceback))
        QMessageBox.critical(None, "Unexpected Error", f"An unexpected error occurred:\n\n{exc_value}")
