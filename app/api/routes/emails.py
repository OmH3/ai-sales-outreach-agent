"""Email generation endpoints"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from pydantic import BaseModel

from app.models.lead import LeadInput, LeadAnalysis
from app.models.email import EmailOutput, EmailVariation
from app.agents.email_generator import EmailGeneratorAgent
from app.services.llm_service import LLMService
from app.api.dependencies import get_llm_service
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


class GenerateEmailRequest(BaseModel):
    """Request to generate email"""
    lead: LeadInput
    analysis: LeadAnalysis
    tone: str = "consultative"


class GenerateEmailResponse(BaseModel):
    """Response from email generation"""
    status: str
    email: EmailOutput
    validation_passed: bool
    validation_issues: list[str]


class GenerateVariationsRequest(BaseModel):
    """Request to generate email variations"""
    lead: LeadInput
    analysis: LeadAnalysis
    num_variations: int = 2


@router.post("/emails/generate", response_model=GenerateEmailResponse)
async def generate_email(
    request: GenerateEmailRequest,
    llm_service: LLMService = Depends(get_llm_service),
):
    """Generate a personalized email
    
    Args:
        request: Email generation request
        llm_service: LLM service dependency
        
    Returns:
        Generated email
    """
    try:
        logger.info(f"API: Generating email for {request.lead.name}")
        
        # Validate tone
        valid_tones = ["professional", "conversational", "consultative"]
        if request.tone not in valid_tones:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid tone. Must be one of: {valid_tones}",
            )
        
        # Generate email
        email_agent = EmailGeneratorAgent(llm_service)
        email = await email_agent.generate(
            lead=request.lead,
            analysis=request.analysis,
            tone=request.tone,
        )
        
        # Validate
        from app.services.email_service import EmailService
        email_service = EmailService(llm_service)
        is_valid, issues = await email_service.validate_email(email)
        
        return GenerateEmailResponse(
            status="success",
            email=email,
            validation_passed=is_valid,
            validation_issues=issues,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating email: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Email generation error: {str(e)}",
        )


@router.post("/emails/variations", response_model=EmailVariation)
async def generate_email_variations(
    request: GenerateVariationsRequest,
    llm_service: LLMService = Depends(get_llm_service),
):
    """Generate multiple email variations for A/B testing
    
    Args:
        request: Variation generation request
        llm_service: LLM service dependency
        
    Returns:
        Email variations
    """
    try:
        logger.info(f"API: Generating {request.num_variations} email variations")
        
        if request.num_variations < 1 or request.num_variations > 5:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="num_variations must be between 1 and 5",
            )
        
        # Generate variations
        email_agent = EmailGeneratorAgent(llm_service)
        variations = await email_agent.generate_variations(
            lead=request.lead,
            analysis=request.analysis,
            num_variations=request.num_variations,
        )
        
        return variations
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating variations: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Variation generation error: {str(e)}",
        )