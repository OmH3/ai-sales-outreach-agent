"""Email generator agent"""

from typing import Optional
from app.models.lead import LeadInput, LeadAnalysis
from app.models.email import EmailOutput, EmailVariation
from app.services.email_service import EmailService
from app.services.llm_service import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class EmailGeneratorAgent:
    """Agent responsible for generating personalized emails"""
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        """Initialize email generator agent
        
        Args:
            llm_service: LLM service instance
        """
        self.llm_service = llm_service or LLMService()
        self.email_service = EmailService(self.llm_service)
        logger.info("EmailGeneratorAgent initialized")
    
    async def generate(
        self,
        lead: LeadInput,
        analysis: LeadAnalysis,
        tone: str = "consultative",
    ) -> EmailOutput:
        """Generate personalized email
        
        Args:
            lead: Lead input data
            analysis: Lead analysis results
            tone: Email tone
            
        Returns:
            Generated email
        """
        logger.info(f"Generating email for {lead.name} with {tone} tone")
        
        try:
            # Delegate to email service
            email = await self.email_service.generate_email(lead, analysis, tone)
            
            # Validate email quality
            is_valid, issues = await self.email_service.validate_email(email)
            
            if not is_valid:
                logger.warning(f"Email quality issues: {issues}")
                # Could retry with adjustments here
            
            logger.info(
                f"Email generated - "
                f"Words: {email.word_count}, "
                f"Personalization: {len(email.personalization_elements)}"
            )
            
            return email
            
        except Exception as e:
            logger.error(f"Email generation failed: {e}", exc_info=True)
            raise
    
    async def generate_variations(
        self,
        lead: LeadInput,
        analysis: LeadAnalysis,
        num_variations: int = 2,
    ) -> EmailVariation:
        """Generate multiple email variations
        
        Args:
            lead: Lead input data
            analysis: Lead analysis results
            num_variations: Number of variations
            
        Returns:
            Email variations
        """
        logger.info(f"Generating {num_variations + 1} email variations")
        
        try:
            variations = await self.email_service.generate_variations(
                lead,
                analysis,
                num_variations,
            )
            
            logger.info(f"Generated {len(variations.variations) + 1} total emails")
            
            return variations
            
        except Exception as e:
            logger.error(f"Email variation generation failed: {e}", exc_info=True)
            raise
    
    async def refine_email(
        self,
        original_email: EmailOutput,
        feedback: str,
        lead: LeadInput,
        analysis: LeadAnalysis,
    ) -> EmailOutput:
        """Refine email based on feedback
        
        Args:
            original_email: Original email
            feedback: Refinement instructions
            lead: Lead input data
            analysis: Lead analysis
            
        Returns:
            Refined email
        """
        logger.info(f"Refining email based on feedback: {feedback[:50]}...")
        
        # Add feedback to analysis context (simplified approach)
        # In production, you'd have a more sophisticated refinement prompt
        
        # For now, regenerate with different tone if feedback suggests it
        if "more casual" in feedback.lower() or "friendly" in feedback.lower():
            return await self.generate(lead, analysis, tone="conversational")
        elif "more formal" in feedback.lower():
            return await self.generate(lead, analysis, tone="professional")
        else:
            # Default: regenerate with same tone
            return await self.generate(lead, analysis, tone=original_email.tone)