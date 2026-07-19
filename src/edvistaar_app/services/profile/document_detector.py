"""Document type and text metadata detection."""
from __future__ import annotations

import re
from pathlib import Path
from .models import DocumentType


class DocumentDetector:
    """Detects supported document types, encoding, language, and sections."""

    EXTENSION_MAP = {".pdf": DocumentType.PDF, ".docx": DocumentType.DOCX, ".txt": DocumentType.TXT, ".md": DocumentType.MARKDOWN, ".markdown": DocumentType.MARKDOWN, ".rtf": DocumentType.RTF}

    def document_type_for_path(self, path: Path) -> DocumentType:
        return self.EXTENSION_MAP.get(path.suffix.lower(), DocumentType.UNKNOWN)

    def encoding_for_bytes(self, data: bytes) -> str:
        for encoding in ("utf-8-sig", "utf-16", "cp1252", "latin-1"):
            try:
                data.decode(encoding)
                return encoding
            except UnicodeDecodeError:
                continue
        return "latin-1"

    def language_for_text(self, text: str) -> str:
        ascii_letters = sum(ch.isascii() and ch.isalpha() for ch in text)
        letters = sum(ch.isalpha() for ch in text)
        return "en" if letters == 0 or ascii_letters / max(letters, 1) > 0.85 else "unknown"

    def sections_for_text(self, text: str) -> tuple[str, ...]:
        sections: list[str] = []
        for line in text.splitlines():
            clean = line.strip().strip(":")
            if 2 <= len(clean) <= 60 and re.fullmatch(r"[A-Za-z][A-Za-z /&-]+", clean) and (line.isupper() or clean.lower() in KNOWN_SECTIONS):
                sections.append(clean.title())
        return tuple(dict.fromkeys(sections))


KNOWN_SECTIONS = {"summary", "experience", "employment", "education", "skills", "certifications", "projects", "awards", "publications", "volunteer experience", "languages"}
