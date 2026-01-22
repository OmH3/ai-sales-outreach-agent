"""Core configuration and constants"""

from app.core.config import settings
from app.core.prompts import PromptTemplates
from app.core.constants import (
    Industry,
    CompanySize,
    LeadRole,
    INDUSTRY_PAIN_POINTS,
    ROLE_PRIORITIES,
)

__all__ = [
    "settings",
    "PromptTemplates",
    "Industry",
    "CompanySize",
    "LeadRole",
    "INDUSTRY_PAIN_POINTS",
    "ROLE_PRIORITIES",
]