"""Splash screen."""
from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPixmap
from PySide6.QtWidgets import QSplashScreen

class SplashScreen(QSplashScreen):
    def __init__(self) -> None:
        pixmap = QPixmap(560, 320); pixmap.fill(QColor("#0f172a"))
        painter = QPainter(pixmap); painter.setPen(QColor("#38bdf8")); painter.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "Edvistaar\nAI Sales Intelligence Assistant")
        painter.end(); super().__init__(pixmap)
