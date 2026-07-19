"""End-to-end document processing pipeline."""
from __future__ import annotations

import logging
import time
from .merger import ProfileMerger
from .models import ParsedDocument, ProfessionalProfile, ProfileInput
from .normalizer import ProfileNormalizer
from .parsers import DocumentParserRegistry
from .validator import ProfileValidator


class ProfileProcessingPipeline:
    """Transforms user-provided sources into one normalized professional profile."""

    def __init__(self, logger: logging.Logger | None = None) -> None:
        self._logger = logger or logging.getLogger("edvistaar_app.profile")
        self._parsers = DocumentParserRegistry()
        self._normalizer = ProfileNormalizer()
        self._validator = ProfileValidator()
        self._merger = ProfileMerger()

    def process(self, profile_input: ProfileInput) -> tuple[ProfessionalProfile, tuple[ParsedDocument, ...]]:
        started = time.perf_counter()
        documents: list[ParsedDocument] = []
        if profile_input.manual_text.strip():
            documents.append(self._parsers.parse_manual(profile_input.manual_text))
        for path in profile_input.files:
            file_started = time.perf_counter()
            parsed = self._parsers.parse_path(path)
            self._logger.info("Parsed profile document name=%s type=%s duration_ms=%s", parsed.metadata.source_name, parsed.metadata.document_type.value, int((time.perf_counter() - file_started) * 1000))
            documents.append(parsed)
        if not documents and not profile_input.notes.strip() and not profile_input.company_description.strip():
            raise ValueError("At least one profile source is required.")
        profile = self._normalizer.normalize(tuple(documents), profile_input.notes, profile_input.company_description, profile_input.profile_url)
        profile = self._merger.merge((profile,))
        profile = self._with_validation(profile)
        self._logger.info("Profile extraction completed documents=%s duration_ms=%s warnings=%s", len(documents), int((time.perf_counter() - started) * 1000), len(profile.validation_issues))
        return profile, tuple(documents)

    def _with_validation(self, profile: ProfessionalProfile) -> ProfessionalProfile:
        from dataclasses import replace
        return replace(profile, validation_issues=self._validator.validate(profile))
