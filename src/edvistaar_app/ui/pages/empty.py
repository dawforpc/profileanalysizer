from __future__ import annotations
from PySide6.QtWidgets import QVBoxLayout, QWidget
from edvistaar_app.ui.widgets import Card, PageHeader

class EmptyPage(QWidget):
    def __init__(self, title: str, description: str) -> None:
        super().__init__()
        layout = QVBoxLayout(self); layout.setContentsMargins(28, 28, 28, 28); layout.setSpacing(18)
        layout.addWidget(PageHeader(title, description))
        layout.addWidget(Card("No records yet", "This section is ready for production data in a later phase."))
        layout.addStretch()
