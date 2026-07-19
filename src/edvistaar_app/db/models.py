"""SQLAlchemy models for Phase 1 foundation data."""
from __future__ import annotations

from datetime import datetime
from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class AppMetadata(Base):
    """Key-value metadata used by the application foundation."""

    __tablename__ = "app_metadata"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    value: Mapped[str] = mapped_column(String(500), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

class ProfileDocumentRecord(Base):
    """Uploaded document metadata and raw extracted text."""

    __tablename__ = "profile_documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_name: Mapped[str] = mapped_column(String(260), nullable=False)
    document_type: Mapped[str] = mapped_column(String(40), nullable=False)
    metadata_json: Mapped[str] = mapped_column(String, nullable=False)
    raw_text: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class NormalizedProfileRecord(Base):
    """Versioned normalized profile extraction output."""

    __tablename__ = "normalized_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    profile_json: Mapped[str] = mapped_column(String, nullable=False)
    confidence_json: Mapped[str] = mapped_column(String, nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

class CareerIntelligenceRecord(Base):
    """Persisted Phase 4 career intelligence and sales analysis output."""

    __tablename__ = "career_intelligence_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    career_analysis_json: Mapped[str] = mapped_column(String, nullable=False)
    recommendations_json: Mapped[str] = mapped_column(String, nullable=False)
    buying_intent_json: Mapped[str] = mapped_column(String, nullable=False)
    communication_style_json: Mapped[str] = mapped_column(String, nullable=False)
    professional_level_json: Mapped[str] = mapped_column(String, nullable=False)
    industry_analysis_json: Mapped[str] = mapped_column(String, nullable=False)
    confidence_json: Mapped[str] = mapped_column(String, nullable=False)
    provider: Mapped[str] = mapped_column(String(80), nullable=False)
    prompt_version: Mapped[str] = mapped_column(String(40), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
