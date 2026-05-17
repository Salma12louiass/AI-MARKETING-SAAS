"""
API Endpoints - Image Generation Service (ULTRA FAST)
"""

import time
import uuid
import asyncio
from base64 import b64encode
from typing import Dict, Any

from fastapi import APIRouter, HTTPException, status, BackgroundTasks
from prometheus_client import Counter, Histogram

from ...models.requests import ImageGenerationRequest, ImageEditRequest
from ...models.responses import (
    ImageGenerationResponse,
    ImageEditResponse,
    ModelsListResponse,
    ModelInfoResponse,
    HealthResponse,
    ErrorResponse
)
from ...providers.huggingface_provider import HuggingFaceProvider
from ...services.cache_service import CacheService
from ...core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1", tags=["v1"])

# Provider
provider = HuggingFaceProvider()

# Cache service
cache_service = CacheService()

# Métriques Prometheus
generation_counter = Counter(
    'image_generations_total',
    'Total number of image generations',
    ['model', 'status']
)

generation_latency = Histogram(
    'image_generation_latency_ms',
    'Image generation latency in ms',
    ['model']
)


@router.on_event("startup")
async def startup_event():
    """Initialise le provider au démarrage"""
    await provider.initialize()
    logger.info("Image Generation Service started successfully (ULTRA FAST MODE)")


@router.on_event("shutdown")
async def shutdown_event():
    """Nettoie les ressources à l'arrêt"""
    await provider.cleanup()
    logger.info("Image Generation Service stopped")


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    import psutil
    
    is_healthy = await provider.health_check()
    uptime = time.time() - psutil.boot_time()
    
    redis_status = "enabled" if cache_service.enabled else "disabled"
    
    return HealthResponse(
        status="healthy" if is_healthy else "unhealthy",
        service="image-generation-service",
        version="1.0.0",
        uptime_seconds=uptime,
        models_loaded=list(provider.MODEL_MAPPINGS.keys()),
        cache_status=redis_status
    )


@router.get("/models", response_model=ModelsListResponse)
async def list_models():
    """Liste tous les modèles disponibles"""
    models = {
        "stable-diffusion-1.5": {
            "model_id": "stable-diffusion-1.5",
            "name": "Stable Diffusion 1.5 (Fast)",
            "parameters": "860M",
            "image_sizes": ["512x512", "768x768"],
            "default_size": "512x512",
            "strengths": ["Très rapide", "3-10 secondes", "Bonne qualité"],
            "use_cases": ["Product Photos", "Marketing", "Social Media"],
            "memory_required": "6GB RAM",
            "avg_generation_time": "3-10s",
            "languages": ["FR", "EN", "ES", "DE", "IT"]
        },
        "tiny-sd": {
            "model_id": "tiny-sd",
            "name": "Tiny Stable Diffusion (Ultra Fast)",
            "parameters": "250M",
            "image_sizes": ["512x512"],
            "default_size": "512x512",
            "strengths": ["Ultra rapide", "2-5 secondes", "Peu de mémoire"],
            "use_cases": ["Quick prototypes", "Batch generation"],
            "memory_required": "4GB RAM",
            "avg_generation_time": "2-5s",
            "languages": ["EN"]
        }
    }
    
    models_info = {}
    for model_id, config in models.items():
        models_info[model_id] = ModelInfoResponse(**config)
    
    return ModelsListResponse(
        models=models_info,
        default="stable-diffusion-1.5",
        total=len(models_info)
    )


@router.post("/generate/image", response_model=ImageGenerationResponse)
async def generate_image(request: ImageGenerationRequest):
    """
    Génère une image OPTIMISÉE POUR VITESSE
    
    Temps de génération:
    - GPU: 3-8 secondes
    - CPU: 15-25 secondes
    """
    try:
        # Parser la taille
        if request.size:
            size_parts = request.size.split("x")
            width = int(size_parts[0])
            height = int(size_parts[1]) if len(size_parts) > 1 else width
        else:
            width, height = 512, 512  # Taille par défaut plus petite = plus rapide

        logger.info(f"🎨 Generating image: {request.prompt[:50]}...")
        logger.info(f"   Size: {width}x{height}")
        logger.info(f"   Steps: {request.num_inference_steps}")

        start_time = time.time()

        # Génération ULTRA RAPIDE avec steps réduits
        result = await provider.generate(
            prompt=request.prompt,
            model=request.model,
            width=width,
            height=height,
            num_inference_steps=min(request.num_inference_steps, 15),  # Max 15 steps
            guidance_scale=request.guidance_scale,
            negative_prompt=request.negative_prompt,
            seed=request.seed
        )
        
        generation_time_ms = (time.time() - start_time) * 1000
        generation_latency.labels(model=request.model).observe(generation_time_ms)
        generation_counter.labels(model=request.model, status='success').inc()
        
        # Encoder en base64
        image_base64 = b64encode(result.image_data).decode('utf-8')
        
        logger.info(f"✅ Image generated in {generation_time_ms:.0f}ms")

        return ImageGenerationResponse(
            success=True,
            image_id=f"img_{uuid.uuid4().hex[:8]}",
            image_base64=image_base64,
            image_format=result.image_format,
            width=result.width,
            height=result.height,
            model=result.model,
            provider=result.provider,
            prompt=request.prompt,
            negative_prompt=request.negative_prompt,
            seed=request.seed,
            steps=request.num_inference_steps,
            guidance_scale=request.guidance_scale,
            generation_time_ms=generation_time_ms,
            cache_hit=False
        )
        
    except Exception as e:
        generation_counter.labels(model=request.model, status='error').inc()
        logger.error(f"Generation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalServerError", "message": str(e)}
        )


@router.post("/generate/image/fast", response_model=ImageGenerationResponse)
async def generate_image_fast(request: ImageGenerationRequest):
    """
    Endpoint ULTRA RAPIDE pour génération d'images marketing
    
    Optimisations:
    - 512x512 par défaut
    - 10 steps d'inférence
    - Modèle le plus rapide
    """
    # Forcer les paramètres rapides
    request.size = "512x512"
    request.num_inference_steps = min(request.num_inference_steps, 10)
    request.model = "stable-diffusion-1.5"
    
    return await generate_image(request)


@router.delete("/cache")
async def clear_cache(pattern: str = None):
    """Vide le cache Redis"""
    await cache_service.clear(pattern)
    return {"message": "Cache cleared", "pattern": pattern if pattern else "all"}