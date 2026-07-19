"""AI-backed career intelligence and sales analysis."""
from __future__ import annotations

import json
import logging
import time
from dataclasses import asdict
from typing import Protocol
from edvistaar_app.services.ai.base_provider import AIResponse
from edvistaar_app.services.profile.models import ProfessionalProfile
from .models import IntelligenceReport
from .validator import IntelligenceReportValidator


class AnalysisClient(Protocol):
    def analyze(self, prompt_name: str, variables: dict[str, object], response_schema: dict[str, type] | None = None) -> AIResponse: ...


class CareerIntelligenceAnalyzer:
    """Accepts only normalized profiles and returns validated structured intelligence JSON."""

    PROMPTS = ("executive_summary", "career_analysis", "certification_analysis", "buying_intent", "communication_style", "course_matching", "sales_intelligence", "objection_prediction")

    def __init__(self, ai_client: AnalysisClient, logger: logging.Logger | None = None) -> None:
        self._ai_client = ai_client
        self._validator = IntelligenceReportValidator()
        self._logger = logger or logging.getLogger("edvistaar_app.analysis")

    def analyze(self, profile: ProfessionalProfile) -> IntelligenceReport:
        started = time.perf_counter()
        profile_json = json.dumps(profile.to_dict(), ensure_ascii=False)
        response = self._ai_client.analyze("career_analysis", {"normalized_profile_json": profile_json, "prompt_version": "phase4-v1"})
        report = self._validator.from_json(response.content, response.provider, {"prompt_tokens": response.tokens.prompt_tokens, "completion_tokens": response.tokens.completion_tokens, "total_tokens": response.tokens.total_tokens, "estimated_cost_usd": response.tokens.estimated_cost_usd})
        self._logger.info("Career intelligence analysis completed provider=%s prompt_version=%s duration_ms=%s tokens=%s", report.provider, report.prompt_version, int((time.perf_counter() - started) * 1000), report.token_usage.get("total_tokens", 0))
        return report
