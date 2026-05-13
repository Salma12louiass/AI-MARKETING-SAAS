"""
FastAPI Application - Image Generation Service
Point d'entrée principal de l'application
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
    """Lifecycle de l'application

    Gère le démarrage et l'arrêt proprement
    """
    # Startup
    logger.info("Starting Image Generation Service", extra={
        "version": "1.0.0",
        "environment": os.getenv("ENVIRONMENT", "development")
    })

    yield

    # Shutdown
    logger.info("Stopping Image Generation Service")


# Créer l'application FastAPI
app = FastAPI(
    title="Image Generation Service",
    description="Service IA de génération d'images optimisé pour CPU avec modèles open source",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # À configurer selon l'environnement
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
        "documentation": "/docs"
    }


@app.get("/health", tags=["health"])
async def health():
    """Health check simple"""
    return {"status": "healthy"}


@app.on_event("startup")
async def preload_model():
    """Préchauffe le modèle au démarrage"""
    from app.providers.huggingface_provider import HuggingFaceProvider
    provider = HuggingFaceProvider()
    await provider.initialize()
    # Force le chargement du modèle
    await provider.generate("test", "stable-diffusion-1.5", num_inference_steps=1)
    logger.info("✅ Modèle préchargé et prêt !")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8002,
        reload=True,
        log_level=LOG_LEVEL.lower()
    )
