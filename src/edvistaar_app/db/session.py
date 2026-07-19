"""SQLite and SQLAlchemy session management."""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from .models import Base


class DatabaseManager:
    """Creates the SQLite engine, initializes schema, and supplies sessions."""

    def __init__(self, database_file: Path) -> None:
        self._database_file = database_file
        self._engine = create_engine(f"sqlite:///{database_file}", future=True)
        self._session_factory = sessionmaker(bind=self._engine, expire_on_commit=False, future=True)

    def initialize(self) -> None:
        self._database_file.parent.mkdir(parents=True, exist_ok=True)
        Base.metadata.create_all(self._engine)

    @contextmanager
    def session(self) -> Iterator[Session]:
        session = self._session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
