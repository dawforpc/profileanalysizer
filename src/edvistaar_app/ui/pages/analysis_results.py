from __future__ import annotations

import json
from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Slot
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QGroupBox, QHBoxLayout, QLabel, QMessageBox, QPlainTextEdit, QProgressBar, QPushButton, QScrollArea, QVBoxLayout, QWidget
from edvistaar_app.services.analysis.analyzer import CareerIntelligenceAnalyzer
from edvistaar_app.services.analysis.models import IntelligenceReport
from edvistaar_app.services.profile.models import ProfessionalProfile
from edvistaar_app.ui.widgets import PageHeader


class AnalysisSignals(QObject):
    progress = Signal(int, str)
    finished = Signal(object)
    failed = Signal(str)


class AnalysisWorker(QRunnable):
    def __init__(self, analyzer: CareerIntelligenceAnalyzer, profile: ProfessionalProfile) -> None:
        super().__init__()
        self.signals = AnalysisSignals()
        self._analyzer = analyzer
        self._profile = profile
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    @Slot()
    def run(self) -> None:
        if self._cancelled:
            self.signals.failed.emit("Analysis cancelled.")
            return
        self.signals.progress.emit(15, "Preparing normalized profile")
        try:
            report = self._analyzer.analyze(self._profile)
        except Exception as exc:
            self.signals.failed.emit(str(exc))
            return
        if self._cancelled:
            self.signals.failed.emit("Analysis cancelled.")
            return
        self.signals.progress.emit(100, "Analysis complete")
        self.signals.finished.emit(report)


class AnalysisResultsPage(QWidget):
    """Expandable structured AI career intelligence result page."""

    SECTION_ORDER = (
        ("Executive Summary", "executive_summary"),
        ("Career Intelligence", "career_analysis"),
        ("Career Timeline", "career_analysis"),
        ("Professional Level", "professional_level"),
        ("Industry", "industry_detection"),
        ("Decision Maker", "decision_maker_analysis"),
        ("Certification Intelligence", "certification_intelligence"),
        ("Course Recommendations", "course_recommendations"),
        ("Buying Intent", "buying_intent_analysis"),
        ("Sales Insights", "sales_insights"),
        ("Objection Prediction", "objection_prediction"),
        ("AI Confidence", "ai_confidence"),
        ("Overall Analysis Score", "overall_analysis_score"),
    )

    def __init__(self) -> None:
        super().__init__()
        self._worker: AnalysisWorker | None = None
        self._thread_pool = QThreadPool.globalInstance()
        self._content = QVBoxLayout()
        layout = QVBoxLayout(self); layout.setContentsMargins(28, 28, 28, 28); layout.setSpacing(18)
        layout.addWidget(PageHeader("Analysis Results", "Structured AI career intelligence and sales analysis from a normalized profile."))
        controls = QHBoxLayout(); self.progress = QProgressBar(); self.status = QLabel("No analysis running"); self.status.setObjectName("Muted"); cancel = QPushButton("Cancel Analysis"); cancel.clicked.connect(self.cancel_analysis)
        controls.addWidget(self.progress); controls.addWidget(self.status); controls.addWidget(cancel); layout.addLayout(controls)
        scroll = QScrollArea(); scroll.setWidgetResizable(True); container = QWidget(); container.setLayout(self._content); scroll.setWidget(container); layout.addWidget(scroll, 1)

    def run_analysis(self, analyzer: CareerIntelligenceAnalyzer, profile: ProfessionalProfile) -> None:
        if self._worker is not None:
            QMessageBox.information(self, "Analysis", "An analysis request is already running.")
            return
        self._clear(); self.progress.setValue(0); self.status.setText("Starting analysis")
        self._worker = AnalysisWorker(analyzer, profile); self._worker.signals.progress.connect(self._progress); self._worker.signals.finished.connect(self.render_report); self._worker.signals.failed.connect(self._failed); self._thread_pool.start(self._worker)

    def cancel_analysis(self) -> None:
        if self._worker is not None:
            self._worker.cancel(); self.status.setText("Cancellation requested")

    def render_report(self, report: IntelligenceReport) -> None:
        self._worker = None; self._clear(); data = report.to_dict()
        for title, key in self.SECTION_ORDER:
            self._content.addWidget(self._section(title, json.dumps(data.get(key), indent=2, ensure_ascii=False)))
        self._content.addStretch(); self.progress.setValue(100); self.status.setText("Analysis ready")

    def _section(self, title: str, content: str) -> QGroupBox:
        box = QGroupBox(title); box.setCheckable(True); box.setChecked(True)
        layout = QVBoxLayout(box); text = QPlainTextEdit(content); text.setReadOnly(True); copy = QPushButton("Copy Section"); copy.clicked.connect(lambda: QGuiApplication.clipboard().setText(content))
        layout.addWidget(text); layout.addWidget(copy)
        return box

    def _progress(self, value: int, message: str) -> None:
        self.progress.setValue(value); self.status.setText(message)

    def _failed(self, message: str) -> None:
        self._worker = None; self.status.setText("Analysis failed"); QMessageBox.warning(self, "Analysis", message)

    def _clear(self) -> None:
        while self._content.count():
            item = self._content.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
