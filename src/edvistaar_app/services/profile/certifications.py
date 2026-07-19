"""Certification detection."""
from __future__ import annotations

import re
from .models import CertificationMatch


class CertificationDetector:
    """Recognizes common professional and technical certifications."""

    PATTERNS = {
        "PMP": r"\bPMP\b|Project Management Professional",
        "CAPM": r"\bCAPM\b|Certified Associate in Project Management",
        "PMI ACP": r"\bPMI[- ]ACP\b|Agile Certified Practitioner",
        "PMI RMP": r"\bPMI[- ]RMP\b|Risk Management Professional",
        "PgMP": r"\bPgMP\b|Program Management Professional",
        "PfMP": r"\bPfMP\b|Portfolio Management Professional",
        "PRINCE2": r"\bPRINCE2\b",
        "ITIL": r"\bITIL\b",
        "Lean Six Sigma": r"Lean Six Sigma|\bLSS(?:GB|BB|YB)?\b",
        "CSM": r"\bCSM\b|Certified ScrumMaster",
        "PSM": r"\bPSM\b|Professional Scrum Master",
        "SAFe": r"\bSAFe\b|Scaled Agile",
        "Azure": r"\bAzure\b|Microsoft Certified: Azure",
        "AWS": r"\bAWS\b|Amazon Web Services",
        "Google": r"Google Cloud|\bGCP\b",
        "Cisco": r"\bCCNA\b|\bCCNP\b|Cisco Certified",
        "Microsoft": r"Microsoft Certified|\bMCP\b|\bMCSE\b",
    }

    def detect(self, text: str) -> tuple[CertificationMatch, ...]:
        matches: list[CertificationMatch] = []
        for name, pattern in self.PATTERNS.items():
            found = re.search(pattern, text, flags=re.IGNORECASE)
            if found:
                confidence = 0.95 if found.group(0).upper() == name.upper() else 0.85
                matches.append(CertificationMatch(name, confidence, found.group(0)))
        return tuple(matches)
