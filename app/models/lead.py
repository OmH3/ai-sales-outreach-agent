"""Lead data models"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, Any
from datetime import datetime


class LeadInput(BaseModel):
    """Input model for lead information"""
    
    name: str = Field(..., description="Lead's full name")
    role: str = Field(..., description="Job title or role")
    company: str = Field(..., description="Company name")
    industry: str = Field(..., description="Industry category")
    company_size: Optional[str] = Field(None, description="Company size (employees)")
    bio: Optional[str] = Field(None, description="LinkedIn bio or professional summary")
    company_website: Optional[str] = Field(None, description="Company website URL")
    linkedin_url: Optional[str] = Field(None, description="LinkedIn profile URL")
    additional_context: Optional[str] = Field(None, description="Any additional context")
    
    @field_validator('name', 'role', 'company', 'industry')
    @classmethod
    def validate_required_fields(cls, v: str) -> str:
        """Ensure required fields are not empty"""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty")
        return v.strip()
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Alex Chen",
                "role": "Head of Sales",
                "company": "TechFlow CRM",
                "industry": "B2B SaaS",
                "company_size": "50 employees",
                "bio": "Scaling sales operations at fast-growing CRM platform. Previously at Salesforce.",
                "additional_context": "Recently raised Series A funding"
            }
        }


class LeadAnalysis(BaseModel):
    """Complete analysis result for a lead"""
    
    lead_id: str = Field(..., description="Unique lead identifier")
    lead_input: LeadInput = Field(..., description="Original lead input data")
    
    # Analysis results
    pain_points: list[str] = Field(default_factory=list, description="Identified pain points")
    intent_signals: list[str] = Field(default_factory=list, description="Buying intent indicators")
    business_context: str = Field("", description="Company context and stage")
    personalization_hooks: list[str] = Field(default_factory=list, description="Unique personalization angles")
    
    # Scoring
    lead_score: float = Field(..., ge=0, le=10, description="Lead quality score (0-10)")
    score_breakdown: Dict[str, float] = Field(default_factory=dict, description="Score by category")
    quality_tier: str = Field(..., description="High/Medium/Low quality")
    
    # Metadata
    analyzed_at: datetime = Field(default_factory=datetime.utcnow)
    confidence: float = Field(default=0.8, ge=0, le=1, description="Analysis confidence")
    
    class Config:
        json_schema_extra = {
            "example": {
                "lead_id": "lead_123abc",
                "lead_score": 8.5,
                "quality_tier": "High",
                "pain_points": [
                    "Pipeline visibility during rapid scaling",
                    "Sales team productivity optimization",
                    "Forecasting accuracy with growing team"
                ],
                "intent_signals": [
                    "Recent funding round (growth mode)",
                    "Hiring sales reps (scaling indicator)",
                    "Senior sales role (decision authority)"
                ]
            }
        }