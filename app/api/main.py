"""FastAPI application entry point"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import time

from app.core.config import settings
from app.api.routes import leads, emails, health
from app.utils.logger import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events"""
    # Startup
    logger.info("🚀 Starting Sales Outreach Agent API")
    logger.info(f"Model: {settings.model_name}")
    logger.info(f"Environment: {'DEBUG' if settings.debug else 'PRODUCTION'}")
    
    yield
    
    # Shutdown
    logger.info("👋 Shutting down Sales Outreach Agent API")


# Create FastAPI app
app = FastAPI(
    title="AI Sales Outreach Agent API",
    description="Intelligent sales outreach automation with lead analysis, email generation, and follow-up strategy",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc", # will remove this
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request, call_next):
    """Add processing time header to responses"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "status": "error"},
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "status": "error"},
    )

# Include routers
app.include_router(
    health.router,
    prefix=settings.api_prefix,
    tags=["health"],
)

app.include_router(
    leads.router,
    prefix=settings.api_prefix,
    tags=["leads"],
)

app.include_router(
    emails.router,
    prefix=settings.api_prefix,
    tags=["emails"],
)

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "AI Sales Outreach Agent API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }