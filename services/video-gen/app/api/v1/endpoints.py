"""
API v1 Endpoints - Video Generation Service
Endpoints principaux pour la génération de vidéos
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from typing import Optional
import logging

from app.models.requests import VideoGenerationRequest, VideoEditRequest
from app.models.responses import (
    VideoGenerationResponse,
    ModelsListResponse,
    HealthResponse
)
from app.providers.huggingface_provider import HuggingFaceVideoProvider
from app.services.video_generation_service import VideoGenerationService

logger = logging.getLogger(__name__)
router = APIRouter()

# Instances globales (à remplacer par dependency injection)
video_provider = HuggingFaceVideoProvider()
video_service = VideoGenerationService(provider=video_provider)


@router.on_event("startup")
async def startup_event():
    """Initialisation au démarrage"""
    await video_provider.initialize()
    logger.info("Video Generation Service initialized successfully")


@router.post(
    "/generate/video",
    response_model=VideoGenerationResponse,
    summary="Generate marketing video",
    description="Génère une vidéo marketing à partir d'une description textuelle"
)
async def generate_video(
    request: VideoGenerationRequest,
    background_tasks: BackgroundTasks
):
    """
    Génère une vidéo marketing

    Exemples d'utilisation :
    - Générer une publicité produit
    - Créer du contenu pour TikTok/Reels/Shorts
    - Faire une démo produit
    - Créer un teaser campaign

    Modèles disponibles :
    - zeroscope-small : Rapide, léger, social media (2-4s)
    - zeroscope-medium : Meilleure qualité, plus long (4-8s)
    - modelscope : Style cinématique
    """

    try:
        logger.info(f"Video generation request: model={request.model}, prompt={request.prompt[:50]}...")

        result = await video_service.generate(
            prompt=request.prompt,
            model=request.model.value,
            duration=request.duration,
            fps=request.fps,
            aspect_ratio=request.aspect_ratio.value,
            style=request.style.value,
            negative_prompt=request.negative_prompt,
            language=request.language,
            seed=request.seed,
            num_videos=request.num_videos
        )

        return VideoGenerationResponse(
            video_id=result.video_path.split("/")[-1].replace(".mp4", ""),
            video_url=result.video_url,
            video_path=result.video_path,
            model=result.model,
            provider=result.provider,
            duration_sec=result.duration_sec,
            fps=result.fps,
            resolution=result.resolution,
            size_mb=result.size_mb,
            generation_time_ms=result.generation_time_ms,
            cache_hit=result.cache_hit,
            metadata=result.metadata or {}
        )

    except Exception as e:
        logger.error(f"Video generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Video generation failed: {str(e)}"
        )


@router.get(
    "/models",
    response_model=ModelsListResponse,
    summary="List available video models",
    description="Liste tous les modèles IA de génération vidéo disponibles"
)
async def list_models():
    """
    Retourne la liste des modèles disponibles
    Avec leurs spécifications et cas d'usage
    """

    try:
        models = await video_service.get_available_models()

        return ModelsListResponse(
            models=models,
            default="zeroscope-small",
            total=len(models)
        )

    except Exception as e:
        logger.error(f"Failed to list models: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list models: {str(e)}"
        )


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Vérifie si le service de génération vidéo est fonctionnel"
)
async def health_check():
    """
    Health check du service
    Vérifie :
    - Provider est fonctionnel
    - Modèles peuvent être chargés
    - Cache est accessible
    - Output directory est accessible
    """

    import time

    is_healthy = await video_service.health_check()

    return HealthResponse(
        status="healthy" if is_healthy else "unhealthy",
        service="video-generation",
        version="1.0.0",
        models_loaded=[],  # Sera rempli plus tard
        cache_status="unknown",  # Sera rempli plus tard
        uptime_seconds=time.time()
    )
