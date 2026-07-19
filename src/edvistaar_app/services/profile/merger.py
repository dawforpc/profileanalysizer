"""Profile merging and version history."""
from __future__ import annotations

from dataclasses import replace
from .models import CertificationMatch, ConfidenceValue, ProfessionalProfile, SkillMatch
from .timeline import CareerTimelineEngine
from .validator import ProfileValidator


class ProfileMerger:
    """Merges multiple normalized profiles, preferring confident newer values and avoiding duplicates."""

    def merge(self, profiles: tuple[ProfessionalProfile, ...]) -> ProfessionalProfile:
        if not profiles:
            return ProfessionalProfile()
        base = profiles[-1]
        full_name = self._best([p.full_name for p in profiles])
        current_title = self._best([p.current_job_title for p in profiles])
        current_employer = self._best([p.current_employer for p in profiles])
        employment = tuple(dict.fromkeys(entry for profile in profiles for entry in profile.employment_history))
        education = tuple(dict.fromkeys(entry for profile in profiles for entry in profile.education))
        skills = self._unique_skills(tuple(skill for profile in profiles for skill in profile.skills))
        certifications = self._unique_certs(tuple(cert for profile in profiles for cert in profile.certifications))
        timeline = CareerTimelineEngine().build(employment)
        merged = replace(base, full_name=full_name, current_job_title=current_title, current_employer=current_employer, previous_employers=tuple(ConfidenceValue(entry.employer, entry.confidence, "merged") for entry in employment[:-1]), employment_history=employment, education=education, skills=skills, soft_skills=tuple(skill for skill in skills if skill.category in {"Soft Skills", "Communication", "Negotiation", "Stakeholder Management", "Leadership"}), technical_skills=tuple(skill for skill in skills if skill.category not in {"Soft Skills", "Communication", "Negotiation", "Stakeholder Management", "Leadership"}), certifications=certifications, linked_urls=tuple(dict.fromkeys(url for profile in profiles for url in profile.linked_urls)), source_documents=tuple(dict.fromkeys(doc for profile in profiles for doc in profile.source_documents)), timeline=timeline, version=max(profile.version for profile in profiles) + 1)
        return replace(merged, validation_issues=ProfileValidator().validate(merged))

    def _best(self, values: list[ConfidenceValue | None]) -> ConfidenceValue | None:
        present = [value for value in values if value is not None and value.value]
        return max(present, key=lambda value: value.confidence) if present else None

    def _unique_skills(self, skills: tuple[SkillMatch, ...]) -> tuple[SkillMatch, ...]:
        by_key: dict[tuple[str, str], SkillMatch] = {}
        for skill in skills:
            key = (skill.name.lower(), skill.category.lower())
            if key not in by_key or skill.confidence > by_key[key].confidence:
                by_key[key] = skill
        return tuple(by_key.values())

    def _unique_certs(self, certifications: tuple[CertificationMatch, ...]) -> tuple[CertificationMatch, ...]:
        by_name: dict[str, CertificationMatch] = {}
        for certification in certifications:
            key = certification.name.lower()
            if key not in by_name or certification.confidence > by_name[key].confidence:
                by_name[key] = certification
        return tuple(by_name.values())
