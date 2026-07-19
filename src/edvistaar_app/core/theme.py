"""Theme and global stylesheet management."""
from __future__ import annotations

from PySide6.QtWidgets import QApplication


class ThemeManager:
    """Applies application-wide Windows 11 inspired light and dark themes."""

    DARK = {"bg":"#0f172a","surface":"#111827","card":"#1f2937","text":"#f8fafc","muted":"#94a3b8","accent":"#38bdf8","border":"#334155"}
    LIGHT = {"bg":"#f5f7fb","surface":"#ffffff","card":"#ffffff","text":"#0f172a","muted":"#64748b","accent":"#2563eb","border":"#dbe3ef"}

    def __init__(self, app: QApplication) -> None:
        self._app = app
        self.current_theme = "dark"

    def apply(self, theme: str) -> None:
        if theme not in {"dark", "light"}:
            raise ValueError("Theme must be 'dark' or 'light'.")
        self.current_theme = theme
        palette = self.DARK if theme == "dark" else self.LIGHT
        self._app.setStyleSheet(self._stylesheet(palette))

    def _stylesheet(self, c: dict[str, str]) -> str:
        return f"""
        QWidget {{ background: {c['bg']}; color: {c['text']}; font-family: 'Segoe UI'; font-size: 14px; }}
        #TopBar, #SideBar, #StatusBar {{ background: {c['surface']}; border: 1px solid {c['border']}; }}
        #PageTitle {{ font-size: 28px; font-weight: 700; }}
        #Card {{ background: {c['card']}; border: 1px solid {c['border']}; border-radius: 18px; }}
        QPushButton {{ background: {c['accent']}; color: white; border: 0; border-radius: 10px; padding: 10px 14px; font-weight: 600; }}
        QPushButton:hover {{ opacity: 0.92; }}
        QPushButton#NavButton {{ background: transparent; color: {c['muted']}; text-align: left; padding: 12px 14px; border-radius: 12px; }}
        QPushButton#NavButton:checked {{ background: {c['accent']}; color: white; }}
        QLabel#Muted {{ color: {c['muted']}; }}
        QLineEdit, QTextEdit, QComboBox {{ background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 10px; padding: 9px; }}
        QFrame#Divider {{ background: {c['border']}; max-height: 1px; }}
        """
