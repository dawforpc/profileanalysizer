from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

from edvistaar_app.services.profile.certifications import CertificationDetector
from edvistaar_app.services.profile.document_detector import DocumentDetector
from edvistaar_app.services.profile.exporter import ProfileExporter
from edvistaar_app.services.profile.models import DocumentType, ProfileInput
from edvistaar_app.services.profile.normalizer import ProfileNormalizer
from edvistaar_app.services.profile.parsers import DocumentParserRegistry
from edvistaar_app.services.profile.pipeline import ProfileProcessingPipeline
from edvistaar_app.services.profile.skills import SkillExtractor
from edvistaar_app.services.profile.timeline import CareerTimelineEngine


def test_txt_parser_detects_metadata(tmp_path: Path) -> None:
    path = tmp_path / "profile.txt"
    path.write_text("Jane Smith\nExperience\nProject Manager at BuildCo 2019-Present\nPMP AWS", encoding="utf-8")
    parsed = DocumentParserRegistry().parse_path(path)
    assert parsed.metadata.document_type == DocumentType.TXT
    assert parsed.metadata.word_count >= 7
    assert "Experience" in parsed.metadata.section_names


def test_docx_parser_extracts_paragraphs_and_tables(tmp_path: Path) -> None:
    path = tmp_path / "resume.docx"
    xml = """<?xml version='1.0' encoding='UTF-8' standalone='yes'?>
    <w:document xmlns:w='http://schemas.openxmlformats.org/wordprocessingml/2006/main'><w:body>
      <w:p><w:r><w:t>Jane Smith</w:t></w:r></w:p>
      <w:p><w:r><w:t>Program Manager at CloudCo 2020-Present</w:t></w:r></w:p>
      <w:tbl><w:tr><w:tc><w:p><w:r><w:t>Skill</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>AWS</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
    </w:body></w:document>"""
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", xml)
    parsed = DocumentParserRegistry().parse_path(path)
    assert "Jane Smith" in parsed.text
    assert parsed.metadata.has_tables is True
    assert parsed.tables[0][0] == ("Skill", "AWS")


def test_pdf_parser_fallback_extracts_text_and_page_count(tmp_path: Path) -> None:
    path = tmp_path / "resume.pdf"
    path.write_bytes(b"%PDF-1.4\n/Type /Page\nJane Smith PMP Project Manager at BuildCo 2018-2022")
    parsed = DocumentParserRegistry().parse_path(path)
    assert parsed.metadata.document_type == DocumentType.PDF
    assert parsed.metadata.page_count == 1
    assert "Jane Smith" in parsed.text


def test_skill_and_certification_extraction() -> None:
    text = "PMP certified leader with AWS, Azure, risk management, negotiation, and stakeholder management experience."
    certifications = CertificationDetector().detect(text)
    skills = SkillExtractor().extract(text)
    assert {cert.name for cert in certifications} >= {"PMP", "AWS", "Azure"}
    assert {skill.category for skill in skills} >= {"Risk", "Negotiation", "Stakeholder Management"}


def test_normalization_and_timeline() -> None:
    parsed = DocumentParserRegistry().parse_manual("Jane Smith\nSenior Project Manager at BuildCo 2019-Present\nProject Manager at OldCo 2015-2018\n10 years experience\nPMP\nEnglish")
    profile = ProfileNormalizer().normalize((parsed,))
    assert profile.full_name is not None and profile.full_name.value == "Jane Smith"
    assert profile.current_employer is not None
    assert profile.certifications[0].name == "PMP"
    assert profile.timeline.average_tenure_months is not None


def test_pipeline_exports_structured_profile(tmp_path: Path) -> None:
    profile, documents = ProfileProcessingPipeline().process(ProfileInput(manual_text="Jane Smith\nProject Manager at BuildCo 2019-Present\nPMP AWS"))
    exported = ProfileExporter().to_json(profile)
    assert documents[0].metadata.document_type == DocumentType.MANUAL
    assert "BuildCo" in exported


def test_database_persistence_when_sqlalchemy_available(tmp_path: Path) -> None:
    pytest.importorskip("sqlalchemy")
    from edvistaar_app.db.session import DatabaseManager
    from edvistaar_app.services.profile.repository import ProfileRepository

    database = DatabaseManager(tmp_path / "profiles.db")
    database.initialize()
    profile, documents = ProfileProcessingPipeline().process(ProfileInput(manual_text="Jane Smith\nProject Manager at BuildCo 2019-Present\nPMP"))
    record_id = ProfileRepository(database).save(profile, documents)
    assert record_id == 1
