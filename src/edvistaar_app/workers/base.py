"""Reusable worker thread framework."""
from __future__ import annotations

from collections.abc import Callable
from typing import Generic, TypeVar
from PySide6.QtCore import QObject, QRunnable, Signal, Slot

T = TypeVar("T")


class WorkerSignals(QObject, Generic[T]):
    finished = Signal(object)
    failed = Signal(Exception)


class Worker(QRunnable, Generic[T]):
    """Runs a callable in Qt's global thread pool and emits completion signals."""

    def __init__(self, task: Callable[[], T]) -> None:
        super().__init__()
        self.signals: WorkerSignals[T] = WorkerSignals()
        self._task = task

    @Slot()
    def run(self) -> None:
        try:
            self.signals.finished.emit(self._task())
        except Exception as exc:
            self.signals.failed.emit(exc)
