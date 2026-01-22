"""Follow-up strategy models"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum


class TouchpointChannel(str, Enum):
    """Communication channels for touchpoints"""
    EMAIL = "email"
    LINKEDIN = "linkedin"
    PHONE = "phone"
    VIDEO = "video_message"


class TouchpointType(str, Enum):
    """Types of follow-up content"""
    VALUE_ADD = "value_add"  # Case study, resource, insight
    CHECK_IN = "check_in"  # Gentle reminder
    BREAKUP = "breakup"  # Final attempt
    SOCIAL_PROOF = "social_proof"  # Customer success story
    EDUCATIONAL = "educational"  # Industry insight


class FollowUpTouchpoint(BaseModel):
    """Individual touchpoint in follow-up sequence"""
    
    sequence_number: int = Field(..., description="Position in sequence (1, 2, 3...)")
    day: int = Field(..., description="Days after initial contact")
    channel: TouchpointChannel = Field(..., description="Communication channel")
    touchpoint_type: TouchpointType = Field(..., description="Type of content")
    
    subject_angle: str = Field(..., description="Subject/message angle")
    content_description: str = Field(..., description="What to say/share")
    objective: str = Field(..., description="Goal of this touchpoint")
    
    # Optional actual content
    draft_message: Optional[str] = Field(None, description="Draft email/message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "sequence_number": 2,
                "day": 3,
                "channel": "email",
                "touchpoint_type": "value_add",
                "subject_angle": "Quick case study relevant to TechFlow",
                "content_description": "Share 1-page case study of similar company",
                "objective": "Demonstrate value with concrete example"
            }
        }


class FollowUpStrategy(BaseModel):
    """Complete follow-up strategy for a lead"""
    
    strategy_id: str = Field(..., description="Unique strategy identifier")
    lead_id: str = Field(..., description="Associated lead ID")
    
    # Strategy overview
    total_touchpoints: int = Field(..., description="Number of planned touchpoints")
    duration_days: int = Field(..., description="Total campaign duration")
    cadence_type: str = Field(..., description="aggressive/moderate/gentle")
    
    # Touchpoints
    touchpoints: List[FollowUpTouchpoint] = Field(..., description="Ordered sequence of touchpoints")
    
    # Success criteria
    success_indicators: List[str] = Field(
        default_factory=list,
        description="What indicates progress"
    )
    pause_criteria: List[str] = Field(
        default_factory=list,
        description="When to stop or change approach"
    )
    
    # Recommendations
    priority_level: str = Field(..., description="High/Medium/Low priority")
    recommended_approach: str = Field(..., description="Overall strategy recommendation")
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "strategy_id": "strat_123",
                "lead_id": "lead_123",
                "total_touchpoints": 4,
                "duration_days": 14,
                "cadence_type": "moderate",
                "priority_level": "High",
                "success_indicators": [
                    "Email open + click",
                    "LinkedIn profile view",
                    "Reply (even if 'not now')"
                ]
            }
        }