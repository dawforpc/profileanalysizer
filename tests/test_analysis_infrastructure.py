from __future__ import annotations

import json
from pathlib import Path

import pytest

from edvistaar_app.services.ai.base_provider import AIResponse, TokenEstimate
from edvistaar_app.services.analysis.analyzer import CareerIntelligenceAnalyzer
from edvistaar_app.services.analysis.validator import AnalysisValidationError, IntelligenceReportValidator
from edvistaar_app.services.profile.models import ConfidenceValue, ProfessionalProfile


def field(value: object, confidence: float = 0.8) -> dict[str, object]:
    return {"value": value, "confidence": confidence, "reasoning": "Supported by normalized profile facts."}


def valid_report() -> dict[str, object]:
    return {
        "executive_summary": {"professional_summary": field("Experienced project leader"), "career_overview": field("Stable growth"), "current_career_stage": field("Senior"), "professional_maturity": field("High"), "overall_profile_strength": field("Strong"), "confidence_score": field(0.82)},
        "career_analysis": {"career_growth_pattern": field("Progressive"), "promotion_trend": field("Positive"), "career_stability": field("Stable"), "average_job_duration": field("48 months"), "leadership_evolution": field("Increasing"), "technical_growth": field("Moderate"), "domain_expertise": field("Project management"), "cross_functional_experience": field("High"), "international_experience": field("Not evidenced"), "consulting_experience": field("Not evidenced"), "management_experience": field("Moderate")},
        "professional_level": {"level": field("Senior Manager")},
        "industry_detection": {"primary_industry": field("IT"), "secondary_industry": field("Operations"), "domain_specialization": field("Cloud delivery"), "transferable_industries": field(["Technology", "Consulting"]), "relevant_business_functions": field(["PMO", "Operations"])},
        "decision_maker_analysis": {"budget_authority": field("Medium"), "hiring_authority": field("Medium"), "training_influence": field("High"), "decision_making_level": field("Department"), "executive_access": field("Moderate"), "procurement_influence": field("Low")},
        "certification_intelligence": {"existing_certifications": field(["PMP"]), "expired_certifications": field([]), "certification_gaps": field(["PMI ACP"]), "renewal_opportunities": field(["PMP Renewal"]), "suggested_learning_path": field(["PMP Renewal", "PMI ACP"]), "certification_priority": field("PMP Renewal first because PMP is present")},
        "career_opportunity_analysis": {"promotion_readiness": field("High"), "career_transition_probability": field("Medium"), "upskilling_need": field("Medium"), "leadership_readiness": field("High"), "consulting_potential": field("Medium"), "program_management_readiness": field("High"), "portfolio_management_readiness": field("Medium")},
        "buying_intent_analysis": {"interest_in_professional_training": field("High"), "need_for_certification": field("High"), "urgency": field("Medium"), "career_motivation": field("Advancement"), "likelihood_of_upskilling": field("High"), "learning_mindset": field("Active"), "return_probability": field(0.74)},
        "course_recommendations": [{"course_name": field("PMP Renewal"), "priority": field("High"), "business_reason": field("Existing PMP indicates renewal relevance"), "career_benefit": field("Maintains credential"), "estimated_purchase_probability": field(0.78)}],
        "communication_style": {"analytical": field("High"), "relationship_focused": field("Medium"), "vision_driven": field("Medium"), "execution_focused": field("High"), "risk_aware": field("High"), "data_driven": field("Medium"), "process_oriented": field("High"), "people_oriented": field("Medium")},
        "sales_insights": {"recommended_sales_angle": field("Credential renewal and advancement"), "recommended_conversation_style": field("Consultative"), "topics_to_emphasize": field(["ROI", "PMI alignment"]), "topics_to_avoid": field(["Entry-level positioning"]), "likely_pain_points": field(["Time constraints"]), "career_aspirations": field(["Program leadership"]), "likely_buying_motivation": field("Career growth")},
        "objection_prediction": [{"objection": field("Too Busy"), "recommended_response": field("Offer flexible schedule options") }],
        "lead_quality": {"overall_opportunity": field("Warm")},
        "ai_confidence": field(0.84),
        "overall_analysis_score": field(82),
    }


class FakeAIClient:
    def analyze(self, prompt_name: str, variables: dict[str, object], response_schema: dict[str, type] | None = None) -> AIResponse:
        assert prompt_name == "career_analysis"
        assert "normalized_profile_json" in variables
        return AIResponse(json.dumps(valid_report()), valid_report(), "fake", "test", 10, TokenEstimate(100, 200, 300, 0.01))


def test_report_validator_accepts_valid_structured_json() -> None:
    report = IntelligenceReportValidator().from_dict(valid_report(), "fake", {"total_tokens": 300})
    assert report.professional_level["level"].value == "Senior Manager"
    assert report.course_recommendations[0].course_name.value == "PMP Renewal"


def test_report_validator_rejects_invalid_confidence() -> None:
    payload = valid_report()
    payload["ai_confidence"] = field(0.5, 1.5)
    with pytest.raises(AnalysisValidationError):
        IntelligenceReportValidator().from_dict(payload, "fake")


def test_report_validator_rejects_non_edvistaar_course() -> None:
    payload = valid_report()
    payload["course_recommendations"][0]["course_name"] = field("Random Course")
    with pytest.raises(AnalysisValidationError):
        IntelligenceReportValidator().from_dict(payload, "fake")


def test_analyzer_uses_normalized_profile_only() -> None:
    profile = ProfessionalProfile(full_name=ConfidenceValue("Jane Smith", 0.8, "test"))
    report = CareerIntelligenceAnalyzer(FakeAIClient()).analyze(profile)
    assert report.provider == "fake"
    assert report.overall_analysis_score.value == 82


def test_analysis_persistence_when_sqlalchemy_available(tmp_path: Path) -> None:
    pytest.importorskip("sqlalchemy")
    from edvistaar_app.db.session import DatabaseManager
    from edvistaar_app.services.analysis.repository import AnalysisRepository

    report = IntelligenceReportValidator().from_dict(valid_report(), "fake")
    database = DatabaseManager(tmp_path / "analysis.db")
    database.initialize()
    assert AnalysisRepository(database).save(report) == 1
