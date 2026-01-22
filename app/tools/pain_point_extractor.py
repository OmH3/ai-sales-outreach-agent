"""Pain point extraction tool"""

from typing import List, Dict, Any
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from app.core.constants import INDUSTRY_PAIN_POINTS, ROLE_PRIORITIES
from app.utils.logger import get_logger

logger = get_logger(__name__)


class PainPointInput(BaseModel):
    """Input schema for pain point extraction"""
    
    role: str = Field(..., description="Job role/title")
    industry: str = Field(..., description="Industry")
    company_size: str = Field(..., description="Company size")
    context: str = Field("", description="Additional context")


class PainPointExtractorTool(BaseTool):
    """Tool for extracting relevant pain points based on lead profile"""
    
    name: str = "pain_point_extractor"
    description: str = (
        "Extracts and prioritizes pain points for a lead based on their role, "
        "industry, and company context. Returns a list of specific, actionable pain points."
    )
    args_schema: type[BaseModel] = PainPointInput
    
    def _run(
        self,
        role: str,
        industry: str,
        company_size: str,
        context: str = "",
    ) -> List[Dict[str, Any]]:
        """Extract pain points synchronously
        
        Args:
            role: Job role
            industry: Industry
            company_size: Company size
            context: Additional context
            
        Returns:
            List of pain point dictionaries
        """
        logger.info(f"Extracting pain points for {role} in {industry}")
        
        pain_points = []
        
        # Get industry-specific pain points
        industry_pains = INDUSTRY_PAIN_POINTS.get(industry, [])
        for pain in industry_pains[:3]:
            pain_points.append({
                "description": pain,
                "source": "industry",
                "relevance": 0.8,
            })
        
        # Get role-specific priorities
        role_key = self._normalize_role(role)
        role_pains = ROLE_PRIORITIES.get(role_key, [])
        for pain in role_pains[:2]:
            pain_points.append({
                "description": f"Challenges with {pain.lower()}",
                "source": "role",
                "relevance": 0.7,
            })
        
        # Company size-specific pain points
        if "startup" in company_size.lower() or "1-10" in company_size:
            pain_points.append({
                "description": "Limited resources and budget constraints",
                "source": "company_size",
                "relevance": 0.6,
            })
        elif "50" in company_size or "small" in company_size.lower():
            pain_points.append({
                "description": "Scaling operations efficiently",
                "source": "company_size",
                "relevance": 0.8,
            })
        
        return pain_points[:5]  # Max 5
    
    async def _arun(self, *args, **kwargs) -> List[Dict[str, Any]]:
        """Async version"""
        return self._run(*args, **kwargs)
    
    def _normalize_role(self, role: str) -> str:
        """Normalize role to match constants
        
        Args:
            role: Raw role string
            
        Returns:
            Normalized role
        """
        role_lower = role.lower()
        
        if "ceo" in role_lower:
            return "CEO"
        elif "cto" in role_lower:
            return "CTO"
        elif "vp" in role_lower and "sales" in role_lower:
            return "VP Sales"
        elif "head" in role_lower and "sales" in role_lower:
            return "Head of Sales"
        elif "vp" in role_lower and "marketing" in role_lower:
            return "VP Marketing"
        
        return "Other"