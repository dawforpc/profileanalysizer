"""Main Windows 11-style application shell."""
from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton, QStackedWidget, QStatusBar, QVBoxLayout, QWidget
from edvistaar_app.core.config import ConfigManager
from edvistaar_app.core.resources import ResourceManager
from edvistaar_app.core.shortcuts import ShortcutManager
from edvistaar_app.core.theme import ThemeManager
from edvistaar_app.ui.pages.dashboard import DashboardPage
from edvistaar_app.ui.pages.empty import EmptyPage
from edvistaar_app.ui.pages.new_analysis import NewAnalysisPage
from edvistaar_app.ui.pages.analysis_results import AnalysisResultsPage
from edvistaar_app.ui.pages.settings import SettingsPage

class MainWindow(QMainWindow):
    def __init__(self, config_manager: ConfigManager, theme_manager: ThemeManager, resources: ResourceManager) -> None:
        super().__init__(); self._config_manager = config_manager; self._theme_manager = theme_manager
        self.setWindowTitle("Edvistaar AI Sales Intelligence Assistant"); self.setWindowIcon(resources.icon())
        cfg = config_manager.config; self.resize(cfg.window_width, cfg.window_height); self.setMinimumSize(1040, 680)
        root = QWidget(); root_layout = QHBoxLayout(root); root_layout.setContentsMargins(14, 14, 14, 14); root_layout.setSpacing(14)
        self._stack = QStackedWidget(); root_layout.addWidget(self._build_sidebar(), 0); root_layout.addWidget(self._stack, 1); self.setCentralWidget(root)
        self._add_pages(cfg.theme); self._build_status_bar(); self._register_shortcuts(); self._button_group.button(0).setChecked(True)
    def _build_sidebar(self) -> QWidget:
        sidebar = QFrame(); sidebar.setObjectName("SideBar"); sidebar.setFixedWidth(250)
        layout = QVBoxLayout(sidebar); layout.setContentsMargins(14, 18, 14, 18); layout.setSpacing(8)
        brand = QLabel("✦ Edvistaar"); brand.setStyleSheet("font-size: 24px; font-weight: 800;"); layout.addWidget(brand); layout.addSpacing(12)
        self._button_group = QButtonGroup(self); self._button_group.setExclusive(True)
        items = [("⌂  Dashboard",0),("＋  New Analysis",1),("▣  Analysis Results",2),("◫  Lead Database",3),("✉  Outreach",4),("◇  Knowledge Base",5),("◷  History",6),("⚙  Settings",7)]
        for text, index in items:
            button = QPushButton(text); button.setObjectName("NavButton"); button.setCheckable(True); button.clicked.connect(lambda checked=False, i=index: self._navigate(i))
            self._button_group.addButton(button, index); layout.addWidget(button)
        layout.addStretch(); return sidebar
    def _add_pages(self, theme: str) -> None:
        self._stack.addWidget(DashboardPage()); self._stack.addWidget(NewAnalysisPage()); self._stack.addWidget(AnalysisResultsPage())
        self._stack.addWidget(EmptyPage("Lead Database", "Central lead repository.")); self._stack.addWidget(EmptyPage("Outreach", "Outreach planning workspace."))
        self._stack.addWidget(EmptyPage("Knowledge Base", "Local knowledge library.")); self._stack.addWidget(EmptyPage("History", "Audit trail and previous activity."))
        self._stack.addWidget(SettingsPage(theme, self._config_manager.config.ai, self._config_manager.paths.data_dir, self._change_theme, self._change_ai_settings))
    def _build_status_bar(self) -> None:
        status = QStatusBar(); status.setObjectName("StatusBar"); status.showMessage("Ready"); self.setStatusBar(status)
    def _register_shortcuts(self) -> None:
        self._shortcuts = ShortcutManager(self); self._shortcuts.register("Ctrl+1", lambda: self._navigate(0)); self._shortcuts.register("Ctrl+N", lambda: self._navigate(1)); self._shortcuts.register("Ctrl+,", lambda: self._navigate(7))
    def _navigate(self, index: int) -> None:
        self._stack.setCurrentIndex(index); button = self._button_group.button(index)
        if button is not None: button.setChecked(True)
        self.statusBar().showMessage(f"{button.text().strip() if button else 'Page'} selected")
    def _change_theme(self, theme: str) -> None:
        self._config_manager.set_theme(theme); self._theme_manager.apply(theme); self.statusBar().showMessage(f"{theme.title()} mode enabled")
    def _change_ai_settings(self, settings) -> None:
        self._config_manager.set_ai_settings(settings); self.statusBar().showMessage("AI provider settings saved")
    def closeEvent(self, event) -> None:  # type: ignore[override]
        self._config_manager.config.window_width = self.width(); self._config_manager.config.window_height = self.height(); self._config_manager.save(); super().closeEvent(event)
