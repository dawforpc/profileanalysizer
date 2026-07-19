"""Persistence for career intelligence reports."""
from __future__ import annotations

import json
from typing import Any
from .models import IntelligenceReport


class AnalysisRepository:
    """Stores Phase 4 analysis results and confidence scores."""

    def __init__(self, database: Any) -> None:
        self._database = database

    def save(self, report: IntelligenceReport) -> int:
        from edvistaar_app.db.models import CareerIntelligenceRecord

        data = report.to_dict()
        with self._database.session() as session:
            record = CareerIntelligenceRecord(
                career_analysis_json=json.dumps(data["career_analysis"], default=str),
                recommendations_json=json.dumps(data["course_recommendations"], default=str),
                buying_intent_json=json.dumps(data["buying_intent_analysis"], default=str),
                communication_style_json=json.dumps(data["communication_style"], default=str),
                professional_level_json=json.dumps(data["professional_level"], default=str),
                industry_analysis_json=json.dumps(data["industry_detection"], default=str),
                confidence_json=json.dumps({"ai_confidence": data["ai_confidence"], "overall_analysis_score": data["overall_analysis_score"]}, default=str),
                provider=report.provider,
                prompt_version=report.prompt_version,
            )
            session.add(record)
            session.flush()
            return int(record.id)
