"""Validated JSON report conversion."""
from __future__ import annotations

from typing import Any
from edvistaar_app.services.ai.json_validator import JsonValidator
from .models import AnalysisField, CourseRecommendation, IntelligenceReport, ObjectionPrediction
from .schema import EDVISTAAR_COURSES, REQUIRED_REPORT_KEYS, SECTION_KEYS


class AnalysisValidationError(ValueError):
    """Raised when an intelligence report violates the Phase 4 schema."""


class IntelligenceReportValidator:
    """Validates malformed JSON, required fields, confidence ranges, and recommendation constraints."""

    def __init__(self) -> None:
        self._json = JsonValidator()

    def from_json(self, content: str, provider: str, token_usage: dict[str, int | float] | None = None) -> IntelligenceReport:
        raw = self._json.parse(content)
        return self.from_dict(raw, provider, token_usage or {})

    def from_dict(self, raw: dict[str, Any], provider: str, token_usage: dict[str, int | float] | None = None) -> IntelligenceReport:
        missing = [key for key in REQUIRED_REPORT_KEYS if key not in raw]
        if missing:
            raise AnalysisValidationError(f"Analysis is missing required sections: {', '.join(missing)}.")
        sections = {name: self._section(raw[name], SECTION_KEYS[name]) for name in SECTION_KEYS}
        recommendations = self._courses(raw["course_recommendations"])
        objections = self._objections(raw["objection_prediction"])
        if not recommendations:
            raise AnalysisValidationError("Analysis must include at least one Edvistaar course recommendation.")
        self._contradictions(sections)
        return IntelligenceReport(
            executive_summary=sections["executive_summary"],
            career_analysis=sections["career_analysis"],
            professional_level=sections["professional_level"],
            industry_detection=sections["industry_detection"],
            decision_maker_analysis=sections["decision_maker_analysis"],
            certification_intelligence=sections["certification_intelligence"],
            career_opportunity_analysis=sections["career_opportunity_analysis"],
            buying_intent_analysis=sections["buying_intent_analysis"],
            course_recommendations=recommendations,
            communication_style=sections["communication_style"],
            sales_insights=sections["sales_insights"],
            objection_prediction=objections,
            lead_quality=sections["lead_quality"],
            ai_confidence=self._field(raw["ai_confidence"], "ai_confidence"),
            overall_analysis_score=self._field(raw["overall_analysis_score"], "overall_analysis_score"),
            provider=provider,
            token_usage=token_usage or {},
        )

    def _section(self, value: Any, required: tuple[str, ...]) -> dict[str, AnalysisField]:
        if not isinstance(value, dict):
            raise AnalysisValidationError("Analysis section must be a JSON object.")
        missing = [key for key in required if key not in value]
        if missing:
            raise AnalysisValidationError(f"Section is missing fields: {', '.join(missing)}.")
        return {key: self._field(value[key], key) for key in required}

    def _field(self, value: Any, name: str) -> AnalysisField:
        if not isinstance(value, dict):
            raise AnalysisValidationError(f"Field '{name}' must be an object with value, confidence, and reasoning.")
        if set(("value", "confidence", "reasoning")) - set(value):
            raise AnalysisValidationError(f"Field '{name}' must include value, confidence, and reasoning.")
        confidence = float(value["confidence"])
        if not 0 <= confidence <= 1:
            raise AnalysisValidationError(f"Field '{name}' has invalid confidence {confidence}.")
        if value["value"] in (None, ""):
            raise AnalysisValidationError(f"Field '{name}' has an empty value.")
        if not str(value["reasoning"]).strip():
            raise AnalysisValidationError(f"Field '{name}' is missing reasoning.")
        return AnalysisField(value["value"], confidence, str(value["reasoning"]))

    def _courses(self, values: Any) -> tuple[CourseRecommendation, ...]:
        if not isinstance(values, list):
            raise AnalysisValidationError("course_recommendations must be a list.")
        courses: list[CourseRecommendation] = []
        for item in values:
            if not isinstance(item, dict):
                raise AnalysisValidationError("Each course recommendation must be an object.")
            course = CourseRecommendation(self._field(item.get("course_name"), "course_name"), self._field(item.get("priority"), "priority"), self._field(item.get("business_reason"), "business_reason"), self._field(item.get("career_benefit"), "career_benefit"), self._field(item.get("estimated_purchase_probability"), "estimated_purchase_probability"))
            if str(course.course_name.value) not in EDVISTAAR_COURSES:
                raise AnalysisValidationError(f"Unsupported Edvistaar course recommendation: {course.course_name.value}.")
            courses.append(course)
        return tuple(courses)

    def _objections(self, values: Any) -> tuple[ObjectionPrediction, ...]:
        if not isinstance(values, list):
            raise AnalysisValidationError("objection_prediction must be a list.")
        return tuple(ObjectionPrediction(self._field(item.get("objection"), "objection"), self._field(item.get("recommended_response"), "recommended_response")) for item in values if isinstance(item, dict))

    def _contradictions(self, sections: dict[str, dict[str, AnalysisField]]) -> None:
        level = str(sections["professional_level"]["level"].value).lower()
        management = str(sections["career_analysis"]["management_experience"].value).lower()
        if level in {"entry level", "associate"} and "high" in management:
            raise AnalysisValidationError("Contradictory analysis: junior level with high management experience.")
