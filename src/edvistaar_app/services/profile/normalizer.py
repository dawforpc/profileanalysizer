"""Profile normalization from parsed document text."""
from __future__ import annotations

import re
from .certifications import CertificationDetector
from .models import ConfidenceValue, ContactInformation, EducationEntry, EmploymentEntry, ParsedDocument, ProfessionalProfile
from .skills import SkillExtractor
from .timeline import CareerTimelineEngine


class ProfileNormalizer:
    """Converts extracted text from one or more sources into a normalized profile."""

    EMAIL = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.IGNORECASE)
    PHONE = re.compile(r"(?:(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)?\d{3}[\s.-]?\d{4})")
    URL = re.compile(r"https?://[^\s)]+|www\.[^\s)]+", re.IGNORECASE)

    def __init__(self) -> None:
        self._skills = SkillExtractor()
        self._certifications = CertificationDetector()
        self._timeline = CareerTimelineEngine()

    def normalize(self, documents: tuple[ParsedDocument, ...], notes: str = "", company_description: str = "", profile_url: str = "") -> ProfessionalProfile:
        text = "\n".join([doc.text for doc in documents] + [notes, company_description])
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        employment = self._employment(lines)
        education = self._education(lines)
        skills = self._skills.extract(text)
        certifications = self._certifications.detect(text)
        timeline = self._timeline.build(employment)
        urls = tuple(dict.fromkeys([*self.URL.findall(text), *([profile_url] if profile_url else [])]))
        all_skill_names = {skill.name for skill in skills}
        technical = tuple(skill for skill in skills if skill.category in {"IT", "Cloud", "Cybersecurity", "Data", "Construction", "Healthcare", "Finance", "Manufacturing", "Quality", "Operations"})
        soft = tuple(skill for skill in skills if skill.category in {"Soft Skills", "Communication", "Negotiation", "Stakeholder Management", "Leadership"})
        return ProfessionalProfile(
            full_name=self._full_name(lines),
            current_job_title=ConfidenceValue(employment[-1].title, 0.7, "employment") if employment and employment[-1].title else None,
            current_employer=ConfidenceValue(employment[-1].employer, 0.7, "employment") if employment else None,
            previous_employers=tuple(ConfidenceValue(item.employer, item.confidence, "employment") for item in employment[:-1]),
            years_experience=self._years_experience(text),
            industry=self._industry(text),
            country=self._country(text),
            location=self._location(lines),
            employment_history=employment,
            education=education,
            skills=skills,
            soft_skills=soft,
            technical_skills=technical,
            languages=self._languages(text),
            certifications=certifications,
            projects=self._section_values(lines, "projects"),
            awards=self._section_values(lines, "awards"),
            publications=self._section_values(lines, "publications"),
            volunteer_experience=self._section_values(lines, "volunteer"),
            career_summary=self._summary(lines),
            linked_urls=urls,
            contact_information=ContactInformation(tuple(dict.fromkeys(self.EMAIL.findall(text))), tuple(dict.fromkeys(self.PHONE.findall(text)))),
            timeline=timeline,
            validation_issues=self._timeline.validation_issues(employment),
            source_documents=tuple(doc.metadata.source_name for doc in documents),
        )

    def _full_name(self, lines: list[str]) -> ConfidenceValue | None:
        for line in lines[:6]:
            if 2 <= len(line.split()) <= 4 and re.fullmatch(r"[A-Z][A-Za-z.'-]+(?:\s+[A-Z][A-Za-z.'-]+)+", line):
                return ConfidenceValue(line, 0.8, "header")
        return None

    def _employment(self, lines: list[str]) -> tuple[EmploymentEntry, ...]:
        entries: list[EmploymentEntry] = []
        pattern = re.compile(r"(?P<title>[A-Za-z /&.-]{3,})\s+(?:at|@|-)\s+(?P<employer>[A-Za-z0-9 .,&-]{2,}?)(?:\s+\(?(?P<start>(?:19|20)\d{2})\s*[-–]\s*(?P<end>Present|Current|(?:19|20)\d{2})\)?)?$", re.IGNORECASE)
        for line in lines:
            match = pattern.search(line)
            if match:
                entries.append(EmploymentEntry(match.group("employer").strip(), match.group("title").strip(), match.group("start") or "", match.group("end") or "", confidence=0.75))
        return tuple(dict.fromkeys(entries))

    def _education(self, lines: list[str]) -> tuple[EducationEntry, ...]:
        entries: list[EducationEntry] = []
        for line in lines:
            if re.search(r"\b(University|College|Institute|MBA|BSc|MSc|Bachelor|Master|PhD)\b", line, re.IGNORECASE):
                entries.append(EducationEntry(line, confidence=0.65))
        return tuple(entries)

    def _years_experience(self, text: str) -> ConfidenceValue | None:
        match = re.search(r"(\d{1,2})\+?\s+years? (?:of )?experience", text, re.IGNORECASE)
        return ConfidenceValue(match.group(1), 0.85, "text") if match else None

    def _industry(self, text: str) -> ConfidenceValue | None:
        for industry in ("Construction", "Healthcare", "Finance", "IT", "Manufacturing", "Operations"):
            if re.search(r"\b" + industry + r"\b", text, re.IGNORECASE):
                return ConfidenceValue(industry, 0.65, "keyword")
        return None

    def _country(self, text: str) -> ConfidenceValue | None:
        for country in ("United States", "USA", "India", "UAE", "United Kingdom", "Canada", "Australia"):
            if country.lower() in text.lower():
                return ConfidenceValue(country, 0.7, "keyword")
        return None

    def _location(self, lines: list[str]) -> ConfidenceValue | None:
        for line in lines[:10]:
            if re.search(r"\b[A-Z][a-z]+,\s*[A-Z]{2}\b", line):
                return ConfidenceValue(line, 0.7, "header")
        return None

    def _languages(self, text: str) -> tuple[ConfidenceValue, ...]:
        found = [lang for lang in ("English", "Hindi", "Arabic", "Spanish", "French", "German", "Mandarin") if re.search(r"\b" + lang + r"\b", text, re.IGNORECASE)]
        return tuple(ConfidenceValue(lang, 0.75, "keyword") for lang in found)

    def _summary(self, lines: list[str]) -> ConfidenceValue | None:
        for line in lines:
            if len(line.split()) >= 12:
                return ConfidenceValue(line, 0.55, "first_long_line")
        return None

    def _section_values(self, lines: list[str], keyword: str) -> tuple[ConfidenceValue, ...]:
        values = [line for line in lines if keyword.lower() in line.lower() and len(line) > len(keyword) + 3]
        return tuple(ConfidenceValue(value, 0.55, "section") for value in values[:10])
