"""Email output models"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class EmailOutput(BaseModel):
    """Generated email output"""
    
    subject_line: str = Field(..., description="Email subject line")
    email_body: str = Field(..., description="Email body content")
    tone: str = Field(default="professional", description="Email tone used")
    
    # Metadata
    word_count: Optional[int] = Field(None, description="Email body word count")
    personalization_elements: List[str] = Field(
        default_factory=list,
        description="Specific personalization elements used"
    )
    cta: str = Field("", description="Call-to-action used")
    
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "subject_line": "Scaling sales pipeline at TechFlow CRM",
                "email_body": "Hi Alex,\n\nI noticed you're scaling operations at TechFlow CRM...",
                "tone": "consultative",
                "personalization_elements": [
                    "Referenced recent Series A",
                    "Mentioned sales scaling challenge",
                    "Acknowledged growth stage"
                ],
                "cta": "Would you be open to a quick chat?"
            }
        }


class EmailVariation(BaseModel):
    """Multiple email variations for A/B testing"""
    
    primary_email: EmailOutput
    variations: List[EmailOutput] = Field(default_factory=list)
    recommended_variant: str = Field(default="primary", description="Which variant to use")
    
    class Config:
        json_schema_extra = {
            "example": {
                "primary_email": {"subject_line": "...", "email_body": "..."},
                "variations": [],
                "recommended_variant": "primary"
            }
        }