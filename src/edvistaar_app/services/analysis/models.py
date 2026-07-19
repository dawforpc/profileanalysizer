"""Structured business intelligence report models."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any


class ProfessionalLevel(str, Enum):
    ENTRY = "Entry Level"
    ASSOCIATE = "Associate"
    MID = "Mid-Level"
    SENIOR = "Senior"
    LEAD = "Lead"
    MANAGER = "Manager"
    SENIOR_MANAGER = "Senior Manager"
    DIRECTOR = "Director"
    HEAD = "Head"
    VP = "VP"
    CXO = "CXO"


class OpportunityTemperature(str, Enum):
    HOT = "Hot"
    WARM = "Warm"
    COLD = "Cold"
    LOW_PRIORITY = "Low Priority"


@dataclass(frozen=True, slots=True)
class AnalysisField:
    value: Any
    confidence: float
    reasoning: str


@dataclass(frozen=True, slots=True)
class CourseRecommendation:
    course_name: AnalysisField
    priority: AnalysisField
    business_reason: AnalysisField
    career_benefit: AnalysisField
    estimated_purchase_probability: AnalysisField


@dataclass(frozen=True, slots=True)
class ObjectionPrediction:
    objection: AnalysisField
    recommended_response: AnalysisField


@dataclass(frozen=True, slots=True)
class IntelligenceReport:
    executive_summary: dict[str, AnalysisField]
    career_analysis: dict[str, AnalysisField]
    professional_level: dict[str, AnalysisField]
    industry_detection: dict[str, AnalysisField]
    decision_maker_analysis: dict[str, AnalysisField]
    certification_intelligence: dict[str, AnalysisField]
    career_opportunity_analysis: dict[str, AnalysisField]
    buying_intent_analysis: dict[str, AnalysisField]
    course_recommendations: tuple[CourseRecommendation, ...]
    communication_style: dict[str, AnalysisField]
    sales_insights: dict[str, AnalysisField]
    objection_prediction: tuple[ObjectionPrediction, ...]
    lead_quality: dict[str, AnalysisField]
    ai_confidence: AnalysisField
    overall_analysis_score: AnalysisField
    provider: str
    prompt_version: str = "phase4-v1"
    token_usage: dict[str, int | float] = field(default_factory=dict)
    analysis_timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat(timespec="seconds"))

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
