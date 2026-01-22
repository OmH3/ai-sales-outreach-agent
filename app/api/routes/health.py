"""Health check endpoints"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from datetime import datetime
from app.core.config import settings
from app.api.dependencies import get_llm_service
from app.services.llm_service import LLMService

router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: datetime
    version: str
    model: str
    debug_mode: bool


class DetailedHealthResponse(HealthResponse):
    """Detailed health check response"""
    llm_available: bool
    services_status: dict


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Basic health check
    
    Returns:
        Health status
    """
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow(),
        version="1.0.0",
        model=settings.model_name,
        debug_mode=settings.debug,
    )


@router.get("/health/detailed", response_model=DetailedHealthResponse)
async def detailed_health_check(
    llm_service: LLMService = Depends(get_llm_service),
):
    """Detailed health check with service status
    
    Returns:
        Detailed health status
    """
    # Test LLM availability
    llm_available = False
    try:
        # Quick test
        test_response = await llm_service.generate_completion(
            system_prompt="You are a helpful assistant.",
            user_prompt="Say 'OK'",
            temperature=0.1,
        )
        llm_available = bool(test_response)
    except Exception:
        pass
    
    return DetailedHealthResponse(
        status="healthy" if llm_available else "degraded",
        timestamp=datetime.utcnow(),
        version="1.0.0",
        model=settings.model_name,
        debug_mode=settings.debug,
        llm_available=llm_available,
        services_status={
            "llm": "up" if llm_available else "down",
            "orchestrator": "up",
            "agents": "up",
        },
    )


@router.get("/health/ping")
async def ping():
    """Simple ping endpoint
    
    Returns:
        Pong response
    """
    return {"ping": "pong"}