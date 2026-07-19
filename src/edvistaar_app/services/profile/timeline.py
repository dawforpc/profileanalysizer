"""Career timeline reconstruction."""
from __future__ import annotations

from datetime import date
import re
from .models import EmploymentEntry, TimelineInsight, ValidationIssue


class CareerTimelineEngine:
    """Reconstructs employment order, tenure, gaps, and progression indicators."""

    def build(self, employment: tuple[EmploymentEntry, ...]) -> TimelineInsight:
        ordered = sorted(employment, key=lambda item: self._year(item.start_date) or 9999)
        order = tuple(item.employer for item in ordered if item.employer)
        promotion_history = tuple(f"{item.employer}: {item.title}" for item in ordered if item.title)
        tenures = [self._tenure_months(item) for item in ordered]
        tenures = [value for value in tenures if value is not None]
        average = round(sum(tenures) / len(tenures), 1) if tenures else None
        gaps = self._gaps(ordered)
        titles = " ".join(item.title.lower() for item in ordered)
        management = "Management responsibilities detected." if any(word in titles for word in ("manager", "director", "lead", "head", "vp")) else "No explicit management evolution detected."
        technical = "Technical specialization detected." if any(word in titles for word in ("engineer", "architect", "developer", "analyst")) else "No explicit technical evolution detected."
        progression = "Career progression available from dated employment history." if ordered else "Insufficient employment history for progression analysis."
        return TimelineInsight(order, promotion_history, average, tuple(gaps), progression, management, technical)

    def validation_issues(self, employment: tuple[EmploymentEntry, ...]) -> tuple[ValidationIssue, ...]:
        issues: list[ValidationIssue] = []
        current_year = date.today().year
        for item in employment:
            start = self._year(item.start_date)
            end = self._year(item.end_date)
            if not item.employer:
                issues.append(ValidationIssue("missing_employer", "Employment entry is missing employer name."))
            if start and end and start > end:
                issues.append(ValidationIssue("impossible_dates", f"Start date after end date for {item.employer}."))
            if start and start > current_year or end and end > current_year:
                issues.append(ValidationIssue("future_employment", f"Future employment date detected for {item.employer}."))
        return tuple(issues)

    def _year(self, value: str) -> int | None:
        match = re.search(r"(19|20)\d{2}", value)
        return int(match.group(0)) if match else None

    def _tenure_months(self, item: EmploymentEntry) -> int | None:
        start = self._year(item.start_date)
        end = self._year(item.end_date) or date.today().year
        return (end - start) * 12 if start and end >= start else None

    def _gaps(self, ordered: list[EmploymentEntry]) -> list[str]:
        gaps: list[str] = []
        for previous, current in zip(ordered, ordered[1:]):
            prev_end = self._year(previous.end_date)
            curr_start = self._year(current.start_date)
            if prev_end and curr_start and curr_start - prev_end > 1:
                gaps.append(f"Gap between {previous.employer} and {current.employer}: {curr_start - prev_end} years")
        return gaps
