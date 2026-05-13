"""
FastAPI Application Entry Point
Text Generation Service for AI Marketing SaaS
"""

import logging
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.endpoints import router as api_v1_router, get_cache_service
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.exceptions import (
    TextGenerationException,
    ModelNotFoundError,
    GenerationTimeoutError,
    RateLimitExceededError,
    CacheError
)

# ============================================================
# PROMETHEUS METRICS (Ticket #12)
# ============================================================
from prometheus_fastapi_instrumentator import Instrumentator

# Setup logging
logger = setup_logging(__name__)

# Create FastAPI app
app = FastAPI(
    title="AI Marketing Text Generation Service",
    description="Generate marketing content with open-source AI models (Llama 3, Phi-3, etc.)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(api_v1_router, prefix="/api/v1", tags=["v1"])

# Initialize Prometheus instrumentation
instrumentator = Instrumentator()
instrumentator.instrument(app).expose(app, endpoint="/metrics")

logger.info("Prometheus metrics initialized at /metrics")

# ============================================================
# EVENT HANDLERS
# ============================================================

@app.on_event("startup")
async def startup_event():
    """
    Initialize cache on startup
    """
    logger.info("=" * 60)
    logger.info("AI Marketing Text Generation Service - Starting")
    logger.info("=" * 60)
    logger.info(f"Debug mode: {settings.DEBUG}")
    logger.info(f"Cache enabled: {settings.CACHE_ENABLED}")
    logger.info(f"Cache TTL: {settings.CACHE_TTL}s")
    logger.info(f"Models directory: {settings.MODELS_DIR}")
    logger.info("Prometheus metrics available at /metrics")
    
    if settings.CACHE_ENABLED:
        try:
            cache = await get_cache_service()
            logger.info("✓ Cache initialized successfully")
        except Exception as e:
            logger.warning(f"Cache initialization failed: {e}")
    
    logger.info("=" * 60)

@app.on_event("shutdown")
async def shutdown_event():
    """
    Cleanup on shutdown
    """
    logger.info("=" * 60)
    logger.info("AI Marketing Text Generation Service - Shutting down")
    logger.info("=" * 60)
    
    if settings.CACHE_ENABLED:
        try:
            cache = await get_cache_service()
            await cache.close()
            logger.info("✓ Cache connection closed")
        except Exception as e:
            logger.warning(f"Error closing cache: {e}")
    
    logger.info("Shutdown complete")
    logger.info("=" * 60)

# ============================================================
# EXCEPTION HANDLERS
# ============================================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.DEBUG else "An error occurred"
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail
        }
    )

# ============================================================
# ROOT ENDPOINTS
# ============================================================

@app.get("/", tags=["root"])
async def root():
    """Service information"""
    return {
        "service": "Text Generation Service",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "health": "/api/v1/health",
            "models": "/api/v1/models",
            "cache_stats": "/api/v1/cache/stats",
            "metrics": "/metrics"
        }
    }

@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "text-generation",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )