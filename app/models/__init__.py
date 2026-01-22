"""Data models and schemas"""

from app.models.lead import LeadInput, LeadAnalysis
from app.models.email import EmailOutput, EmailVariation
from app.models.strategy import FollowUpStrategy, FollowUpTouchpoint
from app.models.analysis import AnalysisResult, PainPoint, LeadScore

__all__ = [
    "LeadInput",
    "LeadAnalysis",
    "EmailOutput",
    "EmailVariation",
    "FollowUpStrategy",
    "FollowUpTouchpoint",
    "AnalysisResult",
    "PainPoint",
    "LeadScore",
]