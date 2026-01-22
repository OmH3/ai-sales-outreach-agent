"""Lead analyzer agent"""

from typing import Optional
from app.models.lead import LeadInput, LeadAnalysis
from app.services.analysis_service import AnalysisService
from app.services.llm_service import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class LeadAnalyzerAgent:
    """Agent responsible for analyzing leads and extracting insights"""
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        """Initialize lead analyzer agent
        
        Args:
            llm_service: LLM service instance
        """
        self.llm_service = llm_service or LLMService()
        self.analysis_service = AnalysisService(self.llm_service)
        logger.info("LeadAnalyzerAgent initialized")
    
    async def analyze(self, lead: LeadInput) -> LeadAnalysis:
        """Analyze a lead and extract insights
        
        Args:
            lead: Lead input data
            
        Returns:
            Complete lead analysis
        """
        logger.info(f"Analyzing lead: {lead.name}")
        
        try:
            # Delegate to analysis service
            analysis = await self.analysis_service.analyze_lead(lead)
            
            # Log key insights
            logger.info(
                f"Analysis complete - "
                f"Score: {analysis.lead_score}/10, "
                f"Quality: {analysis.quality_tier}, "
                f"Pain Points: {len(analysis.pain_points)}"
            )
            
            return analysis
            
        except Exception as e:
            logger.error(f"Lead analysis failed: {e}", exc_info=True)
            raise
    
    async def re_analyze_with_context(
        self,
        lead: LeadInput,
        additional_context: str,
    ) -> LeadAnalysis:
        """Re-analyze lead with additional context
        
        Args:
            lead: Lead input data
            additional_context: Additional context to incorporate
            
        Returns:
            Updated lead analysis
        """
        # Merge additional context
        enhanced_lead = lead.model_copy()
        
        if enhanced_lead.additional_context:
            enhanced_lead.additional_context = (
                f"{enhanced_lead.additional_context}\n\n{additional_context}"
            )
        else:
            enhanced_lead.additional_context = additional_context
        
        return await self.analyze(enhanced_lead)