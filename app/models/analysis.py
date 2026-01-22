"""Analysis result models"""

from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from datetime import datetime


class PainPoint(BaseModel):
    """Individual pain point with context"""
    
    description: str = Field(..., description="Pain point description")
    relevance_score: float = Field(..., ge=0, le=1, description="How relevant (0-1)")
    urgency: str = Field(..., description="High/Medium/Low urgency")
    reasoning: str = Field(..., description="Why this is relevant")
    
    class Config:
        json_schema_extra = {
            "example": {
                "description": "Pipeline visibility during rapid scaling",
                "relevance_score": 0.9,
                "urgency": "High",
                "reasoning": "Recent Series A + hiring sales team = scaling challenges"
            }
        }


class LeadScore(BaseModel):
    """Detailed lead scoring breakdown"""
    
    overall_score: float = Field(..., ge=0, le=10, description="Overall score (0-10)")
    quality_tier: str = Field(..., description="High/Medium/Low")
    
    # Score breakdown
    role_seniority_score: float = Field(..., ge=0, le=2.5)
    company_size_score: float = Field(..., ge=0, le=2.0)
    industry_fit_score: float = Field(..., ge=0, le=2.0)
    intent_signals_score: float = Field(..., ge=0, le=2.0)
    data_completeness_score: float = Field(..., ge=0, le=1.5)
    
    # Reasoning
    reasoning: str = Field(..., description="Explanation of score")
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    
    # Recommendation
    priority_level: str = Field(..., description="Prioritization recommendation")
    recommended_action: str = Field(..., description="Next best action")
    
    class Config:
        json_schema_extra = {
            "example": {
                "overall_score": 8.5,
                "quality_tier": "High",
                "role_seniority_score": 2.3,
                "strengths": ["Senior decision maker", "High growth company"],
                "recommended_action": "Prioritize for immediate outreach"
            }
        }


class AnalysisResult(BaseModel):
    """Complete analysis result combining all components"""
    
    # IDs
    analysis_id: str = Field(..., description="Unique analysis ID")
    lead_id: str = Field(..., description="Associated lead ID")
    
    # Core analysis
    pain_points: List[PainPoint] = Field(..., description="Identified pain points")
    intent_signals: List[str] = Field(default_factory=list)
    business_context: str = Field(..., description="Business context summary")
    personalization_hooks: List[str] = Field(default_factory=list)
    
    # Scoring
    lead_score: LeadScore = Field(..., description="Lead scoring details")
    
    # Generated content
    email: Optional[str] = Field(None, description="Generated email")
    follow_up_strategy: Optional[Dict] = Field(None, description="Follow-up plan")
    
    # Metadata
    analyzed_at: datetime = Field(default_factory=datetime.utcnow)
    processing_time_seconds: Optional[float] = Field(None)
    model_version: str = Field(default="v1")
    
    class Config:
        json_schema_extra = {
            "example": {
                "analysis_id": "analysis_123",
                "lead_id": "lead_123",
                "business_context": "Fast-growing B2B SaaS in scaling phase",
                "analyzed_at": "2026-01-23T10:30:00Z"
            }
        }