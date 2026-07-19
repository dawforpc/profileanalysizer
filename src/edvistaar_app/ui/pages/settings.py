from __future__ import annotations

from collections.abc import Callable
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QCheckBox, QComboBox, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QSlider, QSpinBox, QVBoxLayout, QWidget
from edvistaar_app.services.ai.ai_client import AIClient
from edvistaar_app.services.ai.base_provider import AISettings, ProviderStatus
from edvistaar_app.services.ai.provider_factory import ProviderFactory
from edvistaar_app.ui.widgets import Card, PageHeader


class SettingsPage(QWidget):
    """Settings UI for appearance and provider-independent AI configuration."""

    def __init__(self, current_theme: str, ai_settings: AISettings, data_dir, on_theme_changed: Callable[[str], None], on_ai_settings_saved: Callable[[AISettings], None]) -> None:
        super().__init__()
        self._data_dir = data_dir
        self._on_theme_changed = on_theme_changed
        self._on_ai_settings_saved = on_ai_settings_saved
        layout = QVBoxLayout(self); layout.setContentsMargins(28, 28, 28, 28); layout.setSpacing(18)
        layout.addWidget(PageHeader("Settings", "Adjust application preferences and AI provider connectivity."))
        layout.addWidget(self._appearance_card(current_theme))
        layout.addWidget(self._ai_card(ai_settings))
        layout.addStretch()

    def _appearance_card(self, current_theme: str) -> Card:
        card = Card("Appearance", "Switch between premium dark and light Windows 11 themes.")
        form = QFormLayout(); self.theme_combo = QComboBox(); self.theme_combo.addItems(["dark", "light"]); self.theme_combo.setCurrentText(current_theme)
        self.theme_combo.currentTextChanged.connect(self._on_theme_changed)
        form.addRow("Theme", self.theme_combo); card.layout().addItem(form)
        return card

    def _ai_card(self, settings: AISettings) -> Card:
        card = Card("AI Provider", "Configure provider, model, generation parameters, streaming, and connection testing.")
        form = QFormLayout(); form.setSpacing(12)
        self.provider_combo = QComboBox(); self.provider_combo.addItems(ProviderFactory.provider_names()); self.provider_combo.setCurrentText(settings.provider)
        self.api_url_input = QLineEdit(settings.api_base_url)
        self.api_key_input = QLineEdit(settings.api_key); self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.model_input = QLineEdit(settings.model)
        self.temperature_slider = QSlider(Qt.Orientation.Horizontal); self.temperature_slider.setRange(0, 200); self.temperature_slider.setValue(int(settings.temperature * 100))
        self.top_p_slider = QSlider(Qt.Orientation.Horizontal); self.top_p_slider.setRange(1, 100); self.top_p_slider.setValue(int(settings.top_p * 100))
        self.max_tokens = QSpinBox(); self.max_tokens.setRange(1, 200000); self.max_tokens.setValue(settings.max_tokens)
        self.timeout = QSpinBox(); self.timeout.setRange(1, 300); self.timeout.setValue(settings.timeout_seconds)
        self.retry_count = QSpinBox(); self.retry_count.setRange(0, 10); self.retry_count.setValue(settings.retry_count)
        self.streaming = QCheckBox("Enable streaming responses"); self.streaming.setChecked(settings.streaming_enabled)
        self.cache = QCheckBox("Enable local response cache"); self.cache.setChecked(settings.cache_enabled)
        self.connection_status = QLabel("Not tested"); self.connection_status.setObjectName("Muted")
        self.latency_label = QLabel("Latency: —"); self.latency_label.setObjectName("Muted")
        form.addRow("Provider", self.provider_combo); form.addRow("API Base URL", self.api_url_input); form.addRow("API Key", self.api_key_input); form.addRow("Model", self.model_input)
        form.addRow("Temperature", self.temperature_slider); form.addRow("Top P", self.top_p_slider); form.addRow("Max Tokens", self.max_tokens); form.addRow("Timeout", self.timeout); form.addRow("Retry Count", self.retry_count)
        form.addRow("Streaming", self.streaming); form.addRow("Cache", self.cache); form.addRow("Connection", self.connection_status); form.addRow("Latency", self.latency_label)
        actions = QHBoxLayout(); test_button = QPushButton("Test Connection"); save_button = QPushButton("Save"); reset_button = QPushButton("Reset")
        test_button.clicked.connect(self._test_connection); save_button.clicked.connect(self._save); reset_button.clicked.connect(lambda: self._apply(AISettings()))
        actions.addWidget(test_button); actions.addWidget(save_button); actions.addWidget(reset_button); actions.addStretch()
        card.layout().addItem(form); card.layout().addItem(actions)
        return card

    def _settings_from_ui(self) -> AISettings:
        return AISettings(provider=self.provider_combo.currentText(), api_base_url=self.api_url_input.text().strip(), api_key=self.api_key_input.text().strip(), model=self.model_input.text().strip(), temperature=self.temperature_slider.value() / 100, top_p=self.top_p_slider.value() / 100, max_tokens=self.max_tokens.value(), timeout_seconds=self.timeout.value(), retry_count=self.retry_count.value(), streaming_enabled=self.streaming.isChecked(), cache_enabled=self.cache.isChecked())

    def _apply(self, settings: AISettings) -> None:
        self.provider_combo.setCurrentText(settings.provider); self.api_url_input.setText(settings.api_base_url); self.api_key_input.setText(settings.api_key); self.model_input.setText(settings.model)
        self.temperature_slider.setValue(int(settings.temperature * 100)); self.top_p_slider.setValue(int(settings.top_p * 100)); self.max_tokens.setValue(settings.max_tokens); self.timeout.setValue(settings.timeout_seconds); self.retry_count.setValue(settings.retry_count)
        self.streaming.setChecked(settings.streaming_enabled); self.cache.setChecked(settings.cache_enabled); self.connection_status.setText("Reset to defaults"); self.latency_label.setText("Latency: —")

    def _save(self) -> None:
        self._on_ai_settings_saved(self._settings_from_ui()); self.connection_status.setText("Settings saved")

    def _test_connection(self) -> None:
        settings = self._settings_from_ui()
        if settings.provider != "ollama" and not settings.api_key:
            self.connection_status.setText("Failure: API key is required"); return
        if not settings.api_base_url.startswith(("http://", "https://")):
            self.connection_status.setText("Failure: invalid API URL"); return
        result = AIClient(settings, self._data_dir).test_connection()
        self.connection_status.setText("Success" if result.status == ProviderStatus.AVAILABLE else f"Failure: {result.message}")
        self.latency_label.setText(f"Latency: {result.latency_ms} ms")
