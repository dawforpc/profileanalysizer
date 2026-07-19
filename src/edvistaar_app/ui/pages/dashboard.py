from __future__ import annotations
from PySide6.QtWidgets import QGridLayout, QVBoxLayout, QWidget
from edvistaar_app.ui.widgets import Card, MetricCard, PageHeader

class DashboardPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self); layout.setContentsMargins(28, 28, 28, 28); layout.setSpacing(20)
        layout.addWidget(PageHeader("Dashboard", "Operational overview for sales intelligence workflows."))
        grid = QGridLayout(); grid.setSpacing(16)
        for i, (label, value) in enumerate((("Analyses", "0"), ("Leads", "0"), ("Outreach Items", "0"), ("Knowledge Sources", "0"))):
            grid.addWidget(MetricCard(label, value), i // 2, i % 2)
        layout.addLayout(grid)
        layout.addWidget(Card("Getting started", "Use New Analysis to prepare an analysis workspace. Phase 1 focuses on the application foundation and local persistence."))
        layout.addStretch()
