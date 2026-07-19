"""Application entry point."""
from __future__ import annotations
import sys
from PySide6.QtWidgets import QApplication, QMessageBox
from edvistaar_app.core.config import ConfigManager
from edvistaar_app.core.exceptions import ExceptionHandler
from edvistaar_app.core.logging import configure_logging
from edvistaar_app.core.resources import ResourceManager
from edvistaar_app.core.theme import ThemeManager
from edvistaar_app.core.validation import StartupValidator
from edvistaar_app.db.session import DatabaseManager
from edvistaar_app.ui.main_window import MainWindow
from edvistaar_app.ui.splash import SplashScreen

def main() -> int:
    app = QApplication(sys.argv); app.setApplicationName("Edvistaar AI Sales Intelligence Assistant")
    config_manager = ConfigManager(); config = config_manager.load(); logger = configure_logging(config_manager.paths.log_file); ExceptionHandler(logger).install()
    validation = StartupValidator(config_manager.paths.data_dir, config_manager.paths.database_file).validate()
    if not validation.ok:
        QMessageBox.critical(None, "Startup validation failed", validation.message); return 1
    database = DatabaseManager(config_manager.paths.database_file); database.initialize()
    theme_manager = ThemeManager(app); theme_manager.apply(config.theme)
    splash = SplashScreen(); splash.show(); app.processEvents()
    window = MainWindow(config_manager, theme_manager, ResourceManager()); window.show(); splash.finish(window)
    logger.info("Application started")
    return app.exec()

if __name__ == "__main__":
    raise SystemExit(main())
