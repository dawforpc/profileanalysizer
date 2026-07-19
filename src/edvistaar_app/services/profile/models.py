"""Typed professional profile models."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from enum import Enum
from pathlib import Path
from typing import Any


class DocumentType(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"
    MARKDOWN = "markdown"
    RTF = "rtf"
    MANUAL = "manual"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class ConfidenceValue:
    value: str
    confidence: float
    source: str = ""


@dataclass(frozen=True, slots=True)
class ContactInformation:
    emails: tuple[str, ...] = ()
    phones: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class EmploymentEntry:
    employer: str
    title: str = ""
    start_date: str = ""
    end_date: str = ""
    location: str = ""
    description: str = ""
    confidence: float = 0.6


@dataclass(frozen=True, slots=True)
class EducationEntry:
    institution: str
    degree: str = ""
    field: str = ""
    year: str = ""
    confidence: float = 0.6


@dataclass(frozen=True, slots=True)
class CertificationMatch:
    name: str
    confidence: float
    evidence: str


@dataclass(frozen=True, slots=True)
class SkillMatch:
    name: str
    category: str
    confidence: float


@dataclass(frozen=True, slots=True)
class TimelineInsight:
    employment_order: tuple[str, ...] = ()
    promotion_history: tuple[str, ...] = ()
    average_tenure_months: float | None = None
    career_gaps: tuple[str, ...] = ()
    career_progression: str = ""
    management_evolution: str = ""
    technical_evolution: str = ""


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    code: str
    message: str
    severity: str = "warning"


@dataclass(frozen=True, slots=True)
class DocumentMetadata:
    document_type: DocumentType
    source_name: str
    encoding: str
    language: str
    page_count: int
    word_count: int
    has_tables: bool
    has_headers: bool
    section_names: tuple[str, ...]
    image_count: int = 0


@dataclass(frozen=True, slots=True)
class ParsedDocument:
    metadata: DocumentMetadata
    text: str
    tables: tuple[tuple[tuple[str, ...], ...], ...] = ()
    headers: tuple[str, ...] = ()
    links: tuple[str, ...] = ()
    errors: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class ProfessionalProfile:
    full_name: ConfidenceValue | None = None
    current_job_title: ConfidenceValue | None = None
    current_employer: ConfidenceValue | None = None
    previous_employers: tuple[ConfidenceValue, ...] = ()
    years_experience: ConfidenceValue | None = None
    industry: ConfidenceValue | None = None
    country: ConfidenceValue | None = None
    location: ConfidenceValue | None = None
    employment_history: tuple[EmploymentEntry, ...] = ()
    education: tuple[EducationEntry, ...] = ()
    skills: tuple[SkillMatch, ...] = ()
    soft_skills: tuple[SkillMatch, ...] = ()
    technical_skills: tuple[SkillMatch, ...] = ()
    languages: tuple[ConfidenceValue, ...] = ()
    certifications: tuple[CertificationMatch, ...] = ()
    projects: tuple[ConfidenceValue, ...] = ()
    awards: tuple[ConfidenceValue, ...] = ()
    publications: tuple[ConfidenceValue, ...] = ()
    volunteer_experience: tuple[ConfidenceValue, ...] = ()
    career_summary: ConfidenceValue | None = None
    linked_urls: tuple[str, ...] = ()
    contact_information: ContactInformation = ContactInformation()
    timeline: TimelineInsight = TimelineInsight()
    validation_issues: tuple[ValidationIssue, ...] = ()
    source_documents: tuple[str, ...] = ()
    version: int = 1
    extracted_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat(timespec="seconds"))

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ProfileInput:
    manual_text: str = ""
    notes: str = ""
    company_description: str = ""
    profile_url: str = ""
    files: tuple[Path, ...] = ()
