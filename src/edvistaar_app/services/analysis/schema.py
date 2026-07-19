"""JSON schema keys for Phase 4 reports."""
from __future__ import annotations

REQUIRED_REPORT_KEYS = (
    "executive_summary",
    "career_analysis",
    "professional_level",
    "industry_detection",
    "decision_maker_analysis",
    "certification_intelligence",
    "career_opportunity_analysis",
    "buying_intent_analysis",
    "course_recommendations",
    "communication_style",
    "sales_insights",
    "objection_prediction",
    "lead_quality",
    "ai_confidence",
    "overall_analysis_score",
)

SECTION_KEYS = {
    "executive_summary": ("professional_summary", "career_overview", "current_career_stage", "professional_maturity", "overall_profile_strength", "confidence_score"),
    "career_analysis": ("career_growth_pattern", "promotion_trend", "career_stability", "average_job_duration", "leadership_evolution", "technical_growth", "domain_expertise", "cross_functional_experience", "international_experience", "consulting_experience", "management_experience"),
    "professional_level": ("level",),
    "industry_detection": ("primary_industry", "secondary_industry", "domain_specialization", "transferable_industries", "relevant_business_functions"),
    "decision_maker_analysis": ("budget_authority", "hiring_authority", "training_influence", "decision_making_level", "executive_access", "procurement_influence"),
    "certification_intelligence": ("existing_certifications", "expired_certifications", "certification_gaps", "renewal_opportunities", "suggested_learning_path", "certification_priority"),
    "career_opportunity_analysis": ("promotion_readiness", "career_transition_probability", "upskilling_need", "leadership_readiness", "consulting_potential", "program_management_readiness", "portfolio_management_readiness"),
    "buying_intent_analysis": ("interest_in_professional_training", "need_for_certification", "urgency", "career_motivation", "likelihood_of_upskilling", "learning_mindset", "return_probability"),
    "communication_style": ("analytical", "relationship_focused", "vision_driven", "execution_focused", "risk_aware", "data_driven", "process_oriented", "people_oriented"),
    "sales_insights": ("recommended_sales_angle", "recommended_conversation_style", "topics_to_emphasize", "topics_to_avoid", "likely_pain_points", "career_aspirations", "likely_buying_motivation"),
    "lead_quality": ("overall_opportunity",),
}

EDVISTAAR_COURSES = {"PMP Renewal", "PMI ACP", "PMI RMP", "CAPM", "PgMP", "PfMP", "Lean Six Sigma", "ITIL", "Microsoft Project", "Primavera", "Power BI", "Azure", "AWS"}
