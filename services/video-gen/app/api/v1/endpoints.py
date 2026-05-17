
"""
API v1 Endpoints - Video Generation Service
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from typing import Optional
import logging
import time
from pathlib import Path

from app.models.requests import VideoGenerationRequest
from app.models.responses import (
    VideoGenerationResponse,
    ModelsListResponse,
    HealthResponse,
    ErrorResponse
)

from app.core.config import settings
from app.services.video_generation_service import VideoGenerationService
from app.services.video_orchestrator import VideoOrchestrator
from app.providers.base import BaseVideoProvider, VideoGenerationResult

logger = logging.getLogger(__name__)
router = APIRouter()

startup_time = time.time()

video_service: Optional[VideoGenerationService] = None
video_orchestrator: Optional[VideoOrchestrator] = None


def get_video_service() -> VideoGenerationService:
    global video_service

    if video_service is None:
        provider = _create_provider()
        video_service = VideoGenerationService(provider=provider)

    return video_service


def _create_provider() -> BaseVideoProvider:

    if settings.VIDEO_PROVIDER == "marketing":
        from app.providers.marketing_video_provider import MarketingVideoProvider

        logger.info("Using MarketingVideoProvider")

        return MarketingVideoProvider(
            image_api_url=settings.IMAGE_GEN_URL,
            voice_api_url=settings.VOICE_GEN_URL
        )

    else:
        from app.providers.simulation_provider import SimulationVideoProvider

        logger.info("Using SimulationVideoProvider")

        return SimulationVideoProvider()


@router.on_event("startup")
async def startup_event():

    global startup_time
    global video_orchestrator

    startup_time = time.time()

    if settings.VIDEO_PROVIDER == "marketing":

        video_orchestrator = VideoOrchestrator(
            image_api_url=settings.IMAGE_GEN_URL,
            voice_api_url=settings.VOICE_GEN_URL,
            output_dir=settings.VIDEO_OUTPUT_DIR
        )

        logger.info("Video Orchestrator initialized")

    service = get_video_service()

    try:
        await service.provider.initialize()
    except Exception as e:
        logger.warning(f"Provider initialize skipped: {e}")

    logger.info("Video Generation Service initialized successfully")


@router.post(
    "/generate/video",
    response_model=VideoGenerationResponse,
    summary="Generate marketing video",
    description="Génère une vidéo marketing à partir d'une description textuelle"
)
async def generate_video(
    request: VideoGenerationRequest,
    background_tasks: BackgroundTasks,
    service: VideoGenerationService = Depends(get_video_service)
):
    try:
        logger.info(f"Generating video for prompt: {request.prompt[:50]}...")

        background_tasks.add_task(cleanup_old_videos)

        # Utiliser l'orchestrateur
        orchestrator_result = await video_orchestrator.generate_marketing_video(
            prompt=request.prompt,
            duration=request.duration,
            aspect_ratio=request.aspect_ratio.value,
            style=request.style.value,
            language=request.language,
            improve_prompt=True
        )
        
        # Extraire le chemin de la vidéo
        final_video_path = orchestrator_result["video_path"]
        video_path = Path(final_video_path)
        video_id = video_path.stem

        return VideoGenerationResponse(
            video_id=video_id,
            video_url=f"/videos/{video_path.name}",
            video_path=final_video_path,
            model="marketing-orchestrator",
            provider="marketing",
            duration=request.duration,
            fps=24,
            resolution=orchestrator_result["resolution"],
            size_mb=orchestrator_result["size_mb"],
            generation_time_ms=orchestrator_result["generation_time_ms"],
            cache_hit=False,
            metadata=orchestrator_result
        )

    except Exception as e:
        logger.error(f"Video generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Video generation failed: {str(e)}"
        )


@router.get("/health")
async def health_check():

    return HealthResponse(
        status="healthy",
        service="video-generation",
        version=settings.VERSION,
        models_loaded=["marketing-orchestrator"],
        cache_status="healthy",
        uptime_seconds=round(time.time() - startup_time, 2)
    )


@router.get("/models")
async def list_models():

    return ModelsListResponse(
        models={
            "marketing-orchestrator": {
                "name": "Marketing Video Orchestrator",
                "resolution": "1080x1920",
                "type": "Image + Voice + Animation"
            }
        },
        default="marketing-orchestrator",
        total=1
    )


@router.get("/metrics")
async def get_metrics():

    return {
        "provider": settings.VIDEO_PROVIDER,
        "image_gen_url": settings.IMAGE_GEN_URL,
        "voice_gen_url": settings.VOICE_GEN_URL
    }


@router.delete("/cache")
async def clear_cache():

    return {
        "status": "success"
    }


@router.get("/languages")
async def get_languages():

    return {
        "languages": ["en", "fr"],
        "default": "en"
    }


@router.get("/orchestrator/test")
async def test_orchestrator():

    return {
        "status": "ok",
        "provider": settings.VIDEO_PROVIDER,
        "image_gen_url": settings.IMAGE_GEN_URL,
        "voice_gen_url": settings.VOICE_GEN_URL
    }


async def cleanup_old_videos():

    try:

        output_dir = Path(settings.VIDEO_OUTPUT_DIR)

        if not output_dir.exists():
            return

        for file in output_dir.glob("*.mp4"):
            pass

    except Exception as e:
        logger.warning(f"Cleanup failed: {e}")

