"""Persistence adapter for profile extraction outputs."""
from __future__ import annotations

import json
from dataclasses import asdict
from typing import Any
from .models import ParsedDocument, ProfessionalProfile


class ProfileRepository:
    """Stores raw extracted text, document metadata, normalized profile JSON, and confidence data."""

    def __init__(self, database: Any) -> None:
        self._database = database

    def save(self, profile: ProfessionalProfile, documents: tuple[ParsedDocument, ...]) -> int:
        from edvistaar_app.db.models import NormalizedProfileRecord, ProfileDocumentRecord

        with self._database.session() as session:
            for document in documents:
                session.add(ProfileDocumentRecord(source_name=document.metadata.source_name, document_type=document.metadata.document_type.value, metadata_json=json.dumps(asdict(document.metadata), default=str), raw_text=document.text))
            profile_record = NormalizedProfileRecord(profile_json=json.dumps(profile.to_dict(), default=str), confidence_json=json.dumps(self._confidence(profile), default=str), version=profile.version)
            session.add(profile_record)
            session.flush()
            return int(profile_record.id)

    def _confidence(self, profile: ProfessionalProfile) -> dict[str, object]:
        return {
            "full_name": profile.full_name.confidence if profile.full_name else None,
            "current_job_title": profile.current_job_title.confidence if profile.current_job_title else None,
            "current_employer": profile.current_employer.confidence if profile.current_employer else None,
            "skills": {skill.name: skill.confidence for skill in profile.skills},
            "certifications": {cert.name: cert.confidence for cert in profile.certifications},
        }
