"""Company analyzer tool"""

from typing import Dict, Any, List
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from app.utils.logger import get_logger

logger = get_logger(__name__)


class CompanyAnalysisInput(BaseModel):
    """Input schema for company analysis"""
    
    company_name: str = Field(..., description="Company name")
    industry: str = Field(..., description="Industry")
    company_size: str = Field("", description="Company size")
    additional_context: str = Field("", description="Additional context")


class CompanyAnalyzerTool(BaseTool):
    """Tool for analyzing company context and stage"""
    
    name: str = "company_analyzer"
    description: str = (
        "Analyzes company context, growth stage, and business priorities. "
        "Returns insights about company's current situation and likely needs."
    )
    args_schema: type[BaseModel] = CompanyAnalysisInput
    
    def _run(
        self,
        company_name: str,
        industry: str,
        company_size: str = "",
        additional_context: str = "",
    ) -> Dict[str, Any]:
        """Analyze company synchronously
        
        Args:
            company_name: Company name
            industry: Industry
            company_size: Company size
            additional_context: Additional context
            
        Returns:
            Company analysis dict
        """
        logger.info(f"Analyzing company: {company_name}")
        
        analysis = {
            "company_name": company_name,
            "industry": industry,
            "growth_stage": self._determine_growth_stage(company_size, additional_context),
            "likely_priorities": self._determine_priorities(industry, company_size),
            "buying_cycle": self._estimate_buying_cycle(industry, company_size),
            "budget_likelihood": self._estimate_budget(company_size),
        }
        
        return analysis
    
    async def _arun(self, *args, **kwargs) -> Dict[str, Any]:
        """Async version"""
        return self._run(*args, **kwargs)
    
    def _determine_growth_stage(self, company_size: str, context: str) -> str:
        """Determine growth stage
        
        Returns:
            Growth stage
        """
        context_lower = context.lower()
        
        # Check context for signals
        if "series a" in context_lower or "series b" in context_lower:
            return "Growth Stage (Recently Funded)"
        elif "ipo" in context_lower or "public" in context_lower:
            return "Mature/Public Company"
        
        # Check size
        if "1-10" in company_size or "startup" in company_size.lower():
            return "Early Stage Startup"
        elif "50" in company_size or "small" in company_size.lower():
            return "Growth Stage"
        elif "200" in company_size or "medium" in company_size.lower():
            return "Scale-up"
        elif "1000" in company_size or "large" in company_size.lower():
            return "Enterprise"
        
        return "Unknown"
    
    def _determine_priorities(self, industry: str, company_size: str) -> List[str]:
        """Determine likely priorities
        
        Returns:
            List of priorities
        """
        priorities = []
        
        # Industry-based
        if "saas" in industry.lower():
            priorities.extend(["Revenue Growth", "Customer Retention", "Sales Efficiency"])
        elif "fintech" in industry.lower():
            priorities.extend(["Compliance", "Trust Building", "Security"])
        
        # Size-based
        if "startup" in company_size.lower() or "10" in company_size:
            priorities.append("Product-Market Fit")
        elif "50" in company_size or "small" in company_size.lower():
            priorities.append("Scaling Operations")
        
        return priorities[:4]
    
    def _estimate_buying_cycle(self, industry: str, company_size: str) -> str:
        """Estimate buying cycle length
        
        Returns:
            Buying cycle estimate
        """
        if "enterprise" in company_size.lower() or "1000" in company_size:
            return "6-12 months (Enterprise)"
        elif "200" in company_size or "medium" in company_size.lower():
            return "3-6 months (Mid-market)"
        else:
            return "1-3 months (SMB)"
    
    def _estimate_budget(self, company_size: str) -> str:
        """Estimate budget likelihood
        
        Returns:
            Budget estimate
        """
        if "1000" in company_size or "enterprise" in company_size.lower():
            return "High ($50K+ deals likely)"
        elif "200" in company_size or "50" in company_size:
            return "Medium ($10K-$50K deals)"
        else:
            return "Low-Medium ($1K-$10K deals)"