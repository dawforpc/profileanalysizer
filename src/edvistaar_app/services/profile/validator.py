"""Professional profile validation."""
from __future__ import annotations

import re
from datetime import date
from .models import ProfessionalProfile, ValidationIssue


class ProfileValidator:
    """Flags profile issues without silently modifying data."""

    EMAIL = re.compile(r"^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$", re.IGNORECASE)
    PHONE = re.compile(r"^\+?[0-9 ().-]{7,}$")

    def validate(self, profile: ProfessionalProfile) -> tuple[ValidationIssue, ...]:
        issues = list(profile.validation_issues)
        if profile.years_experience is None and not profile.employment_history:
            issues.append(ValidationIssue("missing_experience", "No years of experience or employment history detected."))
        employers = [entry.employer.lower() for entry in profile.employment_history if entry.employer]
        for employer in sorted({name for name in employers if employers.count(name) > 1}):
            issues.append(ValidationIssue("duplicate_company", f"Duplicate employer detected: {employer}."))
        certs = [cert.name.lower() for cert in profile.certifications]
        for cert in sorted({name for name in certs if certs.count(name) > 1}):
            issues.append(ValidationIssue("duplicate_certification", f"Duplicate certification detected: {cert}."))
        for email in profile.contact_information.emails:
            if not self.EMAIL.fullmatch(email):
                issues.append(ValidationIssue("invalid_email", f"Invalid email format: {email}."))
        for phone in profile.contact_information.phones:
            if not self.PHONE.fullmatch(phone):
                issues.append(ValidationIssue("invalid_phone", f"Invalid phone format: {phone}."))
        if self._broken_chronology(profile):
            issues.append(ValidationIssue("broken_chronology", "Employment chronology appears out of order."))
        return tuple(dict.fromkeys(issues))

    def _broken_chronology(self, profile: ProfessionalProfile) -> bool:
        years = []
        for entry in profile.employment_history:
            match = re.search(r"(19|20)\d{2}", entry.start_date)
            if match:
                years.append(int(match.group(0)))
        return years != sorted(years) if len(years) > 1 else False
