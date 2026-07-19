"""Profile export utilities."""
from __future__ import annotations

import csv
import json
from io import StringIO
from .models import ProfessionalProfile


class ProfileExporter:
    """Exports normalized profiles as JSON, Markdown, or CSV."""

    def to_json(self, profile: ProfessionalProfile) -> str:
        return json.dumps(profile.to_dict(), indent=2, ensure_ascii=False)

    def to_markdown(self, profile: ProfessionalProfile) -> str:
        data = profile.to_dict()
        lines = ["# Professional Profile", ""]
        for key in ("full_name", "current_job_title", "current_employer", "years_experience", "industry", "country", "location", "career_summary"):
            value = data.get(key)
            if value:
                lines.append(f"- **{key.replace('_', ' ').title()}**: {value.get('value') if isinstance(value, dict) else value}")
        lines.extend(["", "## Skills"])
        lines.extend(f"- {skill.name} ({skill.category}, {skill.confidence:.0%})" for skill in profile.skills)
        lines.extend(["", "## Certifications"])
        lines.extend(f"- {cert.name} ({cert.confidence:.0%})" for cert in profile.certifications)
        return "\n".join(lines).strip() + "\n"

    def to_csv(self, profile: ProfessionalProfile) -> str:
        buffer = StringIO()
        writer = csv.writer(buffer)
        writer.writerow(["field", "value", "confidence"])
        for field in ("full_name", "current_job_title", "current_employer", "years_experience", "industry", "country", "location"):
            value = getattr(profile, field)
            writer.writerow([field, value.value if value else "", value.confidence if value else ""])
        for skill in profile.skills:
            writer.writerow(["skill", skill.name, skill.confidence])
        for cert in profile.certifications:
            writer.writerow(["certification", cert.name, cert.confidence])
        return buffer.getvalue()
