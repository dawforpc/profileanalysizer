from __future__ import annotations

from pathlib import Path
from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, Signal, Slot
from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMessageBox, QPlainTextEdit, QProgressBar, QPushButton, QTabWidget, QVBoxLayout, QWidget
from edvistaar_app.services.profile.exporter import ProfileExporter
from edvistaar_app.services.profile.models import ProfileInput, ProfessionalProfile
from edvistaar_app.services.profile.pipeline import ProfileProcessingPipeline
from edvistaar_app.ui.widgets import Card, PageHeader


class DropZone(QLabel):
    filesDropped = Signal(list)

    def __init__(self) -> None:
        super().__init__("Drop resumes or profile documents here\nPDF, DOCX, TXT, Markdown, RTF")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumHeight(120)
        self.setAcceptDrops(True)
        self.setObjectName("Card")

    def dragEnterEvent(self, event) -> None:  # type: ignore[override]
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event) -> None:  # type: ignore[override]
        paths = [url.toLocalFile() for url in event.mimeData().urls() if url.isLocalFile()]
        self.filesDropped.emit(paths)


class ProfileWorkerSignals(QObject):
    progress = Signal(int, str)
    finished = Signal(object, object)
    failed = Signal(str)


class ProfileWorker(QRunnable):
    def __init__(self, profile_input: ProfileInput) -> None:
        super().__init__()
        self.signals = ProfileWorkerSignals()
        self._profile_input = profile_input
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    @Slot()
    def run(self) -> None:
        if self._cancelled:
            self.signals.failed.emit("Extraction cancelled.")
            return
        self.signals.progress.emit(10, "Starting document parsing")
        try:
            profile, documents = ProfileProcessingPipeline().process(self._profile_input)
        except Exception as exc:
            self.signals.failed.emit(str(exc))
            return
        if self._cancelled:
            self.signals.failed.emit("Extraction cancelled.")
            return
        self.signals.progress.emit(100, "Extraction complete")
        self.signals.finished.emit(profile, documents)


class NewAnalysisPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._files: list[Path] = []
        self._profile: ProfessionalProfile | None = None
        self._worker: ProfileWorker | None = None
        self._thread_pool = QThreadPool.globalInstance()
        layout = QVBoxLayout(self); layout.setContentsMargins(28, 28, 28, 28); layout.setSpacing(18)
        layout.addWidget(PageHeader("New Analysis", "Ingest profile sources and normalize them into structured professional data. No lead scoring or outreach is performed in Phase 3."))
        input_card = Card("Profile Sources", "Upload one or more documents, paste profile text, add notes, and optionally reference a profile URL without scraping it.")
        content = QVBoxLayout(); self.drop_zone = DropZone(); self.drop_zone.filesDropped.connect(self._add_files); content.addWidget(self.drop_zone)
        actions = QHBoxLayout(); upload = QPushButton("Upload Files"); remove = QPushButton("Remove Document"); clear = QPushButton("Clear Session")
        upload.clicked.connect(self._select_files); remove.clicked.connect(self._remove_selected); clear.clicked.connect(self._clear_session)
        actions.addWidget(upload); actions.addWidget(remove); actions.addWidget(clear); actions.addStretch(); content.addLayout(actions)
        self.document_list = QListWidget(); content.addWidget(self.document_list)
        self.profile_url = QLineEdit(); self.profile_url.setPlaceholderText("Optional profile URL for reference only")
        self.company_description = QPlainTextEdit(); self.company_description.setPlaceholderText("Company description")
        self.manual_text = QPlainTextEdit(); self.manual_text.setPlaceholderText("Paste profile text or clipboard content")
        self.notes = QPlainTextEdit(); self.notes.setPlaceholderText("User notes")
        content.addWidget(self.profile_url); content.addWidget(self.company_description); content.addWidget(self.manual_text); content.addWidget(self.notes)
        input_card.layout().addItem(content); layout.addWidget(input_card)
        run_row = QHBoxLayout(); analyze = QPushButton("Analyze"); cancel = QPushButton("Cancel"); analyze.clicked.connect(self._analyze); cancel.clicked.connect(self._cancel)
        self.progress = QProgressBar(); self.progress.setValue(0); self.status = QLabel("Ready"); self.status.setObjectName("Muted")
        run_row.addWidget(analyze); run_row.addWidget(cancel); run_row.addWidget(self.progress); run_row.addWidget(self.status); layout.addLayout(run_row)
        self.tabs = QTabWidget(); self.extracted_text = QPlainTextEdit(); self.extracted_text.setReadOnly(True); self.structured_profile = QPlainTextEdit(); self.structured_profile.setReadOnly(True); self.confidence = QPlainTextEdit(); self.confidence.setReadOnly(True)
        self.tabs.addTab(self.extracted_text, "Extracted Text"); self.tabs.addTab(self.structured_profile, "Structured Profile"); self.tabs.addTab(self.confidence, "Confidence & Warnings"); layout.addWidget(self.tabs, 1)
        export_row = QHBoxLayout(); export_json = QPushButton("Export JSON"); export_md = QPushButton("Export Markdown"); export_csv = QPushButton("Export CSV")
        export_json.clicked.connect(lambda: self._export("json")); export_md.clicked.connect(lambda: self._export("md")); export_csv.clicked.connect(lambda: self._export("csv"))
        export_row.addWidget(export_json); export_row.addWidget(export_md); export_row.addWidget(export_csv); export_row.addStretch(); layout.addLayout(export_row)

    def _select_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(self, "Upload Profile Documents", "", "Documents (*.pdf *.docx *.txt *.md *.markdown *.rtf)")
        self._add_files(files)

    def _add_files(self, files: list[str]) -> None:
        for item in files:
            path = Path(item)
            if path.exists() and path not in self._files:
                self._files.append(path); self.document_list.addItem(str(path))

    def _remove_selected(self) -> None:
        for item in self.document_list.selectedItems():
            self._files = [path for path in self._files if str(path) != item.text()]
            self.document_list.takeItem(self.document_list.row(item))

    def _clear_session(self) -> None:
        self._files.clear(); self.document_list.clear(); self.manual_text.clear(); self.notes.clear(); self.company_description.clear(); self.profile_url.clear(); self.extracted_text.clear(); self.structured_profile.clear(); self.confidence.clear(); self.progress.setValue(0); self.status.setText("Ready"); self._profile = None

    def _analyze(self) -> None:
        profile_input = ProfileInput(self.manual_text.toPlainText(), self.notes.toPlainText(), self.company_description.toPlainText(), self.profile_url.text().strip(), tuple(self._files))
        self._worker = ProfileWorker(profile_input); self._worker.signals.progress.connect(self._progress); self._worker.signals.finished.connect(self._finished); self._worker.signals.failed.connect(self._failed); self._thread_pool.start(self._worker)

    def _cancel(self) -> None:
        if self._worker is not None:
            self._worker.cancel(); self.status.setText("Cancellation requested")

    def _progress(self, value: int, message: str) -> None:
        self.progress.setValue(value); self.status.setText(message)

    def _finished(self, profile: ProfessionalProfile, documents: object) -> None:
        self._profile = profile
        self.extracted_text.setPlainText("\n\n".join(document.text for document in documents))
        exporter = ProfileExporter(); self.structured_profile.setPlainText(exporter.to_json(profile))
        warnings = [f"{issue.severity.upper()}: {issue.code} - {issue.message}" for issue in profile.validation_issues]
        confidence = [f"{skill.name}: {skill.confidence:.0%}" for skill in profile.skills] + [f"{cert.name}: {cert.confidence:.0%}" for cert in profile.certifications]
        self.confidence.setPlainText("\n".join(confidence + warnings)); self.progress.setValue(100); self.status.setText("Profile normalized")

    def _failed(self, message: str) -> None:
        self.status.setText("Extraction failed"); QMessageBox.warning(self, "Profile Extraction", message)

    def _export(self, kind: str) -> None:
        if self._profile is None:
            QMessageBox.information(self, "Export Profile", "Analyze a profile before exporting."); return
        extension = {"json": "json", "md": "md", "csv": "csv"}[kind]
        path, _ = QFileDialog.getSaveFileName(self, "Export Normalized Profile", f"normalized_profile.{extension}")
        if not path:
            return
        exporter = ProfileExporter()
        content = exporter.to_json(self._profile) if kind == "json" else exporter.to_markdown(self._profile) if kind == "md" else exporter.to_csv(self._profile)
        Path(path).write_text(content, encoding="utf-8")
