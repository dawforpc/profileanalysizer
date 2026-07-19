"""Document parsers for profile ingestion."""
from __future__ import annotations

import importlib
import re
import time
import zipfile
from html import unescape
from pathlib import Path
from xml.etree import ElementTree
from .document_detector import DocumentDetector
from .models import DocumentMetadata, DocumentType, ParsedDocument


class DocumentParseError(RuntimeError):
    """Raised when a document cannot be parsed safely."""


class TextParser:
    def __init__(self, detector: DocumentDetector | None = None) -> None:
        self._detector = detector or DocumentDetector()

    def parse_text(self, text: str, source_name: str, document_type: DocumentType = DocumentType.MANUAL) -> ParsedDocument:
        sections = self._detector.sections_for_text(text)
        headers = tuple(line.strip() for line in text.splitlines() if line.strip().rstrip(":").title() in sections)
        return ParsedDocument(DocumentMetadata(document_type, source_name, "utf-8", self._detector.language_for_text(text), 1, len(text.split()), False, bool(headers), sections), text, headers=headers)

    def parse_path(self, path: Path) -> ParsedDocument:
        data = path.read_bytes()
        encoding = self._detector.encoding_for_bytes(data)
        text = data.decode(encoding, errors="replace")
        doc_type = self._detector.document_type_for_path(path)
        parsed = self.parse_text(text, path.name, doc_type)
        metadata = DocumentMetadata(doc_type, path.name, encoding, parsed.metadata.language, 1, parsed.metadata.word_count, False, parsed.metadata.has_headers, parsed.metadata.section_names)
        return ParsedDocument(metadata, parsed.text, headers=parsed.headers)


class MarkdownParser(TextParser):
    def parse_path(self, path: Path) -> ParsedDocument:
        parsed = super().parse_path(path)
        headers = tuple(re.findall(r"^#{1,6}\s+(.+)$", parsed.text, flags=re.MULTILINE))
        metadata = DocumentMetadata(DocumentType.MARKDOWN, path.name, parsed.metadata.encoding, parsed.metadata.language, 1, parsed.metadata.word_count, "|" in parsed.text, bool(headers), parsed.metadata.section_names)
        return ParsedDocument(metadata, parsed.text, headers=headers)


class RtfParser(TextParser):
    def parse_path(self, path: Path) -> ParsedDocument:
        raw = path.read_text(encoding=self._detector.encoding_for_bytes(path.read_bytes()), errors="replace")
        text = re.sub(r"\\'[0-9a-fA-F]{2}", " ", raw)
        text = re.sub(r"\\[a-zA-Z]+-?\d* ?", " ", text)
        text = unescape(re.sub(r"[{}]", " ", text))
        return self.parse_text(" ".join(text.split()), path.name, DocumentType.RTF)


class DocxParser:
    def __init__(self, detector: DocumentDetector | None = None) -> None:
        self._detector = detector or DocumentDetector()

    def parse_path(self, path: Path) -> ParsedDocument:
        if not zipfile.is_zipfile(path):
            raise DocumentParseError("DOCX file is not a valid Office package.")
        paragraphs: list[str] = []
        tables: list[tuple[tuple[str, ...], ...]] = []
        links: list[str] = []
        with zipfile.ZipFile(path) as archive:
            document_xml = archive.read("word/document.xml")
            rels = archive.read("word/_rels/document.xml.rels") if "word/_rels/document.xml.rels" in archive.namelist() else b""
        root = ElementTree.fromstring(document_xml)
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        for paragraph in root.findall(".//w:p", ns):
            text = "".join(node.text or "" for node in paragraph.findall(".//w:t", ns)).strip()
            if text:
                paragraphs.append(text)
        for table in root.findall(".//w:tbl", ns):
            rows: list[tuple[str, ...]] = []
            for row in table.findall(".//w:tr", ns):
                cells = tuple("".join(node.text or "" for node in cell.findall(".//w:t", ns)).strip() for cell in row.findall(".//w:tc", ns))
                if any(cells):
                    rows.append(cells)
            if rows:
                tables.append(tuple(rows))
        if rels:
            rel_root = ElementTree.fromstring(rels)
            links = [str(item.attrib.get("Target", "")) for item in rel_root if item.attrib.get("TargetMode") == "External"]
        text = "\n".join(paragraphs)
        sections = self._detector.sections_for_text(text)
        metadata = DocumentMetadata(DocumentType.DOCX, path.name, "zip/xml", self._detector.language_for_text(text), 1, len(text.split()), bool(tables), bool(sections), sections)
        return ParsedDocument(metadata, text, tuple(tables), sections, tuple(links))


class PdfParser:
    def __init__(self, detector: DocumentDetector | None = None) -> None:
        self._detector = detector or DocumentDetector()

    def parse_path(self, path: Path) -> ParsedDocument:
        started = time.perf_counter()
        errors: list[str] = []
        text = ""
        page_count = 0
        spec = importlib.util.find_spec("pypdf")
        if spec is not None:
            pypdf = importlib.import_module("pypdf")
            reader = pypdf.PdfReader(str(path))
            if reader.is_encrypted:
                raise DocumentParseError("Encrypted PDFs are not supported without a password.")
            page_count = len(reader.pages)
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        else:
            raw = path.read_bytes()
            text = raw.decode("latin-1", errors="ignore")
            page_count = max(1, text.count("/Type /Page"))
            errors.append("pypdf is not installed; used best-effort text fallback.")
        if not text.strip():
            raise DocumentParseError("PDF contains no extractable text. OCR is not implemented in Phase 3.")
        sections = self._detector.sections_for_text(text)
        metadata = DocumentMetadata(DocumentType.PDF, path.name, "binary", self._detector.language_for_text(text), page_count, len(text.split()), False, bool(sections), sections)
        return ParsedDocument(metadata, text, headers=sections, errors=tuple(errors))


class DocumentParserRegistry:
    def __init__(self, detector: DocumentDetector | None = None) -> None:
        self._detector = detector or DocumentDetector()
        self._text = TextParser(self._detector)
        self._parsers = {DocumentType.TXT: self._text, DocumentType.MARKDOWN: MarkdownParser(self._detector), DocumentType.RTF: RtfParser(self._detector), DocumentType.DOCX: DocxParser(self._detector), DocumentType.PDF: PdfParser(self._detector)}

    def parse_path(self, path: Path) -> ParsedDocument:
        document_type = self._detector.document_type_for_path(path)
        parser = self._parsers.get(document_type)
        if parser is None:
            raise DocumentParseError(f"Unsupported document format: {path.suffix}")
        return parser.parse_path(path)

    def parse_manual(self, text: str, source_name: str = "Manual Entry") -> ParsedDocument:
        if not text.strip():
            raise DocumentParseError("Manual profile text is empty.")
        return self._text.parse_text(text, source_name, DocumentType.MANUAL)
