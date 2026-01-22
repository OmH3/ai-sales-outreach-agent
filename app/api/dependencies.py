"""FastAPI dependencies"""

from typing import Optional
from fastapi import Depends, HTTPException, status
from app.agents.orchestrator import SalesOrchestrator
from app.services.llm_service import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Global instances (singleton pattern)
_orchestrator_instance: Optional[SalesOrchestrator] = None
_llm_service_instance: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """Get LLM service instance (singleton)
    
    Returns:
        LLM service
    """
    global _llm_service_instance
    
    if _llm_service_instance is None:
        _llm_service_instance = LLMService()
        logger.info("LLM service instance created")
    
    return _llm_service_instance


def get_orchestrator(
    llm_service: LLMService = Depends(get_llm_service),
) -> SalesOrchestrator:
    """Get orchestrator instance (singleton)
    
    Args:
        llm_service: LLM service dependency
        
    Returns:
        Sales orchestrator
    """
    global _orchestrator_instance
    
    if _orchestrator_instance is None:
        _orchestrator_instance = SalesOrchestrator(llm_service)
        logger.info("Orchestrator instance created")
    
    return _orchestrator_instance


async def verify_api_health() -> bool:
    """Verify API health
    
    Returns:
        True if healthy
        
    Raises:
        HTTPException if unhealthy
    """
    try:
        # Could add health checks here (DB connection, LLM availability, etc.)
        return True
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service unhealthy",
        )