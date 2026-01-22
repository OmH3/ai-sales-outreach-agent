"""Business constants for sales outreach domain"""

from enum import Enum
from typing import Dict, List


class Industry(str, Enum):
    """Industry categories"""
    B2B_SAAS = "B2B SaaS"
    FINTECH = "FinTech"
    HEALTHTECH = "HealthTech"
    ECOMMERCE = "E-commerce"
    ENTERPRISE_SOFTWARE = "Enterprise Software"
    MARTECH = "MarTech"
    EDTECH = "EdTech"
    CYBERSECURITY = "Cybersecurity"
    AI_ML = "AI/ML"
    OTHER = "Other"


class CompanySize(str, Enum):
    """Company size categories"""
    STARTUP = "1-10"
    SMALL = "11-50"
    MEDIUM = "51-200"
    LARGE = "201-1000"
    ENTERPRISE = "1000+"


class LeadRole(str, Enum):
    """Lead role categories"""
    CEO = "CEO"
    FOUNDER = "Founder"
    CTO = "CTO"
    VP_SALES = "VP Sales"
    HEAD_OF_SALES = "Head of Sales"
    SALES_DIRECTOR = "Sales Director"
    VP_MARKETING = "VP Marketing"
    CMO = "CMO"
    HEAD_OF_GROWTH = "Head of Growth"
    PRODUCT_MANAGER = "Product Manager"
    VP_ENGINEERING = "VP Engineering"
    OTHER = "Other"


# Industry-specific pain points
INDUSTRY_PAIN_POINTS: Dict[str, List[str]] = {
    Industry.B2B_SAAS: [
        "Pipeline visibility and forecasting accuracy",
        "Lead qualification and prioritization",
        "Sales cycle length and velocity",
        "Churn prevention and expansion revenue",
        "Multi-touch attribution",
    ],
    Industry.FINTECH: [
        "Regulatory compliance in sales process",
        "Trust building and credibility",
        "Complex product education",
        "Long enterprise sales cycles",
        "Security and data privacy concerns",
    ],
    Industry.HEALTHTECH: [
        "HIPAA compliance requirements",
        "Clinical validation and ROI proof",
        "Stakeholder alignment (clinical + admin)",
        "Long procurement cycles",
        "Integration with existing systems",
    ],
    Industry.ECOMMERCE: [
        "Customer acquisition costs (CAC)",
        "Conversion rate optimization",
        "Cart abandonment",
        "Customer lifetime value (LTV)",
        "Seasonal demand fluctuations",
    ],
    Industry.ENTERPRISE_SOFTWARE: [
        "Complex stakeholder management",
        "Long sales cycles (6-18 months)",
        "POC/pilot management",
        "Security and compliance requirements",
        "Change management and adoption",
    ],
}

# Role-specific priorities
ROLE_PRIORITIES: Dict[str, List[str]] = {
    LeadRole.CEO: [
        "Revenue growth",
        "Market positioning",
        "Competitive advantage",
        "Team efficiency",
        "Strategic initiatives",
    ],
    LeadRole.VP_SALES: [
        "Pipeline generation",
        "Sales team productivity",
        "Quota attainment",
        "Sales cycle optimization",
        "Forecasting accuracy",
    ],
    LeadRole.HEAD_OF_SALES: [
        "Lead conversion rates",
        "Sales process efficiency",
        "Team performance",
        "CRM adoption",
        "Sales enablement",
    ],
    LeadRole.VP_MARKETING: [
        "Lead generation quality",
        "Marketing attribution",
        "Campaign ROI",
        "Brand awareness",
        "Content effectiveness",
    ],
    LeadRole.CTO: [
        "Technical scalability",
        "System integration",
        "Security and compliance",
        "Development efficiency",
        "Technical debt",
    ],
}

# Email tone configurations
EMAIL_TONES = {
    "professional": "formal, respectful, industry-standard",
    "conversational": "friendly, approachable, authentic",
    "consultative": "advisory, insightful, problem-solving",
}

# Follow-up cadence templates
FOLLOW_UP_TEMPLATES = {
    "aggressive": [3, 5, 7, 10, 14],  # Days
    "moderate": [3, 7, 14, 21],
    "gentle": [7, 14, 30],
}

# Lead scoring weights
SCORING_WEIGHTS = {
    "role_seniority": 0.25,
    "company_size": 0.20,
    "industry_fit": 0.20,
    "intent_signals": 0.20,
    "data_completeness": 0.15,
}