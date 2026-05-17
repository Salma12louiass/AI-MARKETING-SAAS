"""
FastAPI Application - Image Generation Service (ULTRA FAST)
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app

from app.core.logging import setup_logging, get_logger
from app.api.v1.endpoints import router as api_v1_router

# Configuration logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = os.getenv("LOG_FORMAT", "text")
LOG_FILE = os.getenv("LOG_FILE", None)

setup_logging(
    level=LOG_LEVEL,
    log_format=LOG_FORMAT,
    log_file=LOG_FILE
)

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle de l'application"""
    # Startup
    logger.info("Starting Image Generation Service (ULTRA FAST MODE)")
    logger.info(f"Version: 1.0.0, Environment: {os.getenv('ENVIRONMENT', 'development')}")

    yield

    # Shutdown
    logger.info("Stopping Image Generation Service")


# Créer l'application FastAPI
app = FastAPI(
    title="Image Generation Service",
    description="Service IA de génération d'images ULTRA RAPIDE (15-30 secondes max)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclure les routes API
app.include_router(api_v1_router)

# Endpoint /metrics pour Prometheus
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


@app.get("/", tags=["root"])
async def root():
    """Racine de l'API"""
    return {
        "service": "Image Generation Service",
        "version": "1.0.0",
        "status": "running",
        "mode": "ULTRA FAST",
        "documentation": "/docs"
    }


@app.get("/health", tags=["health"])
async def health():
    """Health check simple"""
    return {"status": "healthy"}