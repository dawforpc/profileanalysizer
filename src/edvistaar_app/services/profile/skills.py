"""Skill extraction and classification."""
from __future__ import annotations

import re
from .models import SkillMatch


class SkillExtractor:
    """Identifies and classifies skills from profile text."""

    CATALOG = {
        "Project Management": ("project management", "pmp", "program management", "portfolio management"),
        "Leadership": ("leadership", "team leadership", "people management", "management"),
        "Risk": ("risk", "risk management", "mitigation"),
        "Scheduling": ("scheduling", "primavera", "ms project", "critical path"),
        "Construction": ("construction", "epc", "civil", "site management"),
        "Healthcare": ("healthcare", "hospital", "clinical"),
        "Finance": ("finance", "financial", "budgeting", "forecasting"),
        "IT": ("information technology", "software", "systems", "it"),
        "Cloud": ("aws", "azure", "gcp", "cloud"),
        "Cybersecurity": ("cybersecurity", "security", "iso 27001", "soc"),
        "Data": ("data", "analytics", "sql", "python", "power bi", "tableau"),
        "Manufacturing": ("manufacturing", "production", "plant"),
        "Quality": ("quality", "qa", "qc", "six sigma"),
        "Operations": ("operations", "process improvement", "supply chain"),
        "Soft Skills": ("communication", "negotiation", "stakeholder management", "presentation", "collaboration"),
        "Communication": ("communication", "writing", "public speaking"),
        "Negotiation": ("negotiation", "contract negotiation"),
        "Stakeholder Management": ("stakeholder management", "stakeholder engagement"),
    }

    def extract(self, text: str) -> tuple[SkillMatch, ...]:
        lowered = text.lower()
        matches: list[SkillMatch] = []
        seen: set[tuple[str, str]] = set()
        for category, terms in self.CATALOG.items():
            for term in terms:
                if re.search(r"\b" + re.escape(term.lower()) + r"\b", lowered):
                    key = (term.title(), category)
                    if key not in seen:
                        seen.add(key); matches.append(SkillMatch(term.title(), category, 0.85))
        return tuple(matches)
