# Edvistaar AI Sales Intelligence Assistant

Phase 1 builds the production application foundation only. It does not include AI processing or future-phase business logic.

## Folder placement

- `src/edvistaar_app/main.py` contains the PySide6 application bootstrap, startup validation, database initialization, splash screen, and main-window startup.
- `src/edvistaar_app/core/` contains cross-cutting infrastructure: configuration, logging, exception handling, resources, shortcuts, validation, and global theme management.
- `src/edvistaar_app/db/` contains SQLAlchemy declarative models and SQLite session management.
- `src/edvistaar_app/ui/` contains the Windows 11-style shell, reusable widgets, splash screen, and page implementations.
- `src/edvistaar_app/workers/` contains the reusable Qt worker-thread framework.
- `src/edvistaar_app/resources/` contains packaged visual resources such as the application icon.

## Run

```bash
pip install -e .
edvistaar
```
