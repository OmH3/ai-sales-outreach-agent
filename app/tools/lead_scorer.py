"""Lead scorer tool"""

from typing import Dict, Any
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from app.core.constants import SCORING_WEIGHTS
from app.utils.logger import get_logger

logger = get_logger(__name__)


class LeadScoringInput(BaseModel):
    """Input schema for lead scoring"""
    
    role: str = Field(..., description="Job role")
    company_size: str = Field(..., description="Company size")
    industry: str = Field(..., description="Industry")
    has_bio: bool = Field(False, description="Has bio/context")
    has_intent_signals: bool = Field(False, description="Has buying intent signals")


class LeadScorerTool(BaseTool):
    """Tool for quick lead scoring"""
    
    name: str = "lead_scorer"
    description: str = (
        "Quickly scores lead quality (0-10) based on key attributes. "
        "Returns score breakdown and quality assessment."
    )
    args_schema: type[BaseModel] = LeadScoringInput
    
    def _run(
        self,
        role: str,
        company_size: str,
        industry: str,
        has_bio: bool = False,
        has_intent_signals: bool = False,
    ) -> Dict[str, Any]:
        """Score lead
        
        Returns:
            Scoring result dict
        """
        logger.info(f"Scoring lead: {role} at {industry} company")
        
        # Score components
        role_score = self._score_role(role) * 2.5
        size_score = self._score_size(company_size) * 2.0
        industry_score = self._score_industry(industry) * 2.0
        data_score = (1.0 if has_bio else 0.5) * 1.5
        intent_score = (1.5 if has_intent_signals else 0.5) * 2.0
        
        total_score = role_score + size_score + industry_score + data_score + intent_score
        
        # Quality tier
        if total_score >= 7.5:
            quality = "High"
        elif total_score >= 5.0:
            quality = "Medium"
        else:
            quality = "Low"
        
        return {
            "total_score": round(total_score, 1),
            "quality_tier": quality,
            "breakdown": {
                "role": round(role_score, 2),
                "company_size": round(size_score, 2),
                "industry": round(industry_score, 2),
                "data": round(data_score, 2),
                "intent": round(intent_score, 2),
            }
        }
    
    async def _arun(self, *args, **kwargs) -> Dict[str, Any]:
        """Async version"""
        return self._run(*args, **kwargs)
    
    def _score_role(self, role: str) -> float:
        """Score role (0-1)"""
        role_lower = role.lower()
        
        if any(title in role_lower for title in ["ceo", "cto", "founder"]):
            return 1.0
        elif "vp" in role_lower:
            return 0.8
        elif "head" in role_lower or "director" in role_lower:
            return 0.7
        elif "manager" in role_lower:
            return 0.5
        else:
            return 0.3
    
    def _score_size(self, size: str) -> float:
        """Score company size (0-1)"""
        if "50" in size or "200" in size:
            return 1.0
        elif "20" in size or "small" in size.lower():
            return 0.8
        elif "1000" in size or "enterprise" in size.lower():
            return 0.7
        else:
            return 0.5
    
    def _score_industry(self, industry: str) -> float:
        """Score industry fit (0-1)"""
        industry_lower = industry.lower()
        
        if "saas" in industry_lower or "software" in industry_lower:
            return 1.0
        elif "tech" in industry_lower or "fintech" in industry_lower:
            return 0.8
        else:
            return 0.6