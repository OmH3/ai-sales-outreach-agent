"""Lead processing endpoints"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from typing import List, Optional
from pydantic import BaseModel

from app.models.lead import LeadInput
from app.models.analysis import AnalysisResult
from app.agents.orchestrator import SalesOrchestrator
from app.api.dependencies import get_orchestrator
from app.utils.logger import get_logger
from app.utils.validators import validate_lead_input

logger = get_logger(__name__)

router = APIRouter()


class ProcessLeadRequest(BaseModel):
    """Request to process a lead"""
    lead: LeadInput
    include_variations: bool = False


class ProcessLeadResponse(BaseModel):
    """Response from lead processing"""
    status: str
    message: str
    result: Optional[AnalysisResult] = None


class BatchProcessRequest(BaseModel):
    """Request to process multiple leads"""
    leads: List[LeadInput]
    max_concurrent: int = 3


class BatchProcessResponse(BaseModel):
    """Response from batch processing"""
    status: str
    total_leads: int
    successful: int
    failed: int
    results: List[AnalysisResult]


@router.post("/leads/analyze", response_model=ProcessLeadResponse)
async def analyze_lead(
    request: ProcessLeadRequest,
    orchestrator: SalesOrchestrator = Depends(get_orchestrator),
):
    """Analyze a single lead
    
    Args:
        request: Lead processing request
        orchestrator: Sales orchestrator dependency
        
    Returns:
        Analysis result
    """
    try:
        # Validate input
        is_valid, error_msg = validate_lead_input(request.lead)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg,
            )
        
        logger.info(f"API: Analyzing lead {request.lead.name}")
        
        # Process lead
        result = await orchestrator.process_lead(
            lead=request.lead,
            include_variations=request.include_variations,
        )
        
        return ProcessLeadResponse(
            status="success",
            message=f"Lead analyzed successfully - Score: {result.lead_score.overall_score}/10",
            result=result,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing lead: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing lead: {str(e)}",
        )


@router.post("/leads/batch", response_model=BatchProcessResponse)
async def batch_analyze_leads(
    request: BatchProcessRequest,
    background_tasks: BackgroundTasks,
    orchestrator: SalesOrchestrator = Depends(get_orchestrator),
):
    """Process multiple leads in batch
    
    Args:
        request: Batch processing request
        background_tasks: FastAPI background tasks
        orchestrator: Sales orchestrator dependency
        
    Returns:
        Batch processing results
    """
    try:
        # Validate all leads
        for lead in request.leads:
            is_valid, error_msg = validate_lead_input(lead)
            if not is_valid:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid lead {lead.name}: {error_msg}",
                )
        
        logger.info(f"API: Batch processing {len(request.leads)} leads")
        
        # Process batch
        results = await orchestrator.process_batch(
            leads=request.leads,
            max_concurrent=request.max_concurrent,
        )
        
        successful = len(results)
        failed = len(request.leads) - successful
        
        return BatchProcessResponse(
            status="success" if successful > 0 else "failed",
            total_leads=len(request.leads),
            successful=successful,
            failed=failed,
            results=results,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in batch processing: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch processing error: {str(e)}",
        )


@router.get("/leads/{lead_id}", response_model=AnalysisResult)
async def get_lead_analysis(lead_id: str):
    """Get analysis for a specific lead (placeholder - would need DB)
    
    Args:
        lead_id: Lead ID
        
    Returns:
        Analysis result
    """
    # In production, retrieve from database
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Lead retrieval not implemented - add database integration",
    )