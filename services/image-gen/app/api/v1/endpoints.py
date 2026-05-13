"""
API Endpoints - Image Generation Service
"""

import time
import uuid
import asyncio
from base64 import b64encode
from typing import Dict, Any

from fastapi import APIRouter, HTTPException, status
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
from ...utils.prompt_enhancer import prompt_enhancer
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

cache_hits = Counter(
    'image_cache_hits_total',
    'Total number of cache hits',
    ['model']
)

cache_misses = Counter(
    'image_cache_misses_total',
    'Total number of cache misses',
    ['model']
)


@router.on_event("startup")
async def startup_event():
    """Initialise le provider au démarrage"""
    await provider.initialize()
    logger.info("Image Generation Service started successfully")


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
    
    # Vérifier Redis
    redis_status = "enabled" if cache_service.enabled else "disabled"
    
    return HealthResponse(
        status="healthy" if is_healthy else "unhealthy",
        service="image-generation-service",
        version="1.0.0",
        uptime_seconds=uptime,
        models_loaded=list(provider.loaded_models.keys()),
        cache_status=redis_status
    )


@router.get("/models", response_model=ModelsListResponse)
async def list_models():
    """Liste tous les modèles disponibles"""
    models = {
        "stable-diffusion-1.5": {
            "model_id": "stable-diffusion-1.5",
            "name": "Stable Diffusion 1.5",
            "parameters": "860M",
            "image_sizes": ["512x512", "768x768", "512x768"],
            "default_size": "768x768",
            "strengths": ["Fast", "Good Quality", "Open Source"],
            "use_cases": ["Product Photos", "Marketing Visuals", "Social Media"],
            "memory_required": "8GB RAM",
            "avg_generation_time": "3-8s",
            "languages": ["FR", "EN", "ES", "DE", "IT", "PT", "NL"]
        },
        "stable-diffusion-2.1": {
            "model_id": "stable-diffusion-2.1",
            "name": "Stable Diffusion 2.1",
            "parameters": "890M",
            "image_sizes": ["512x512", "768x768", "768x512"],
            "default_size": "768x768",
            "strengths": ["Better Quality", "Open Source"],
            "use_cases": ["Product Photos", "Marketing Visuals", "Art Creation"],
            "memory_required": "8GB RAM",
            "avg_generation_time": "4-10s",
            "languages": ["FR", "EN", "ES", "DE", "IT", "PT", "NL"]
        },
        "sdxl": {
            "model_id": "sdxl",
            "name": "SDXL 1.0",
            "parameters": "3.5B",
            "image_sizes": ["1024x1024", "1152x896"],
            "default_size": "1024x1024",
            "strengths": ["High Quality", "Detailed"],
            "use_cases": ["High-End Marketing", "Print Materials"],
            "memory_required": "16GB RAM",
            "avg_generation_time": "8-15s",
            "languages": ["FR", "EN", "ES", "DE", "IT", "PT", "NL"]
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
    Génère une image à partir d'un prompt avec cache Redis et amélioration multilingue
    """
    try:
        # Parser la taille
        size_parts = request.size.split("x") if request.size else ["768", "768"]
        width = int(size_parts[0])
        height = int(size_parts[1]) if len(size_parts) > 1 else width
        
        # ============================================================
        # 1. AMÉLIORATION DU PROMPT (MULTILINGUE)
        # ============================================================
        language = getattr(request, 'language', 'auto')
        enhanced_prompt, detected_lang = prompt_enhancer.enhance_prompt(
            prompt=request.prompt,
            language=language,
            is_marketing=True
        )
        
        logger.info(f"📝 Original prompt: {request.prompt[:50]}...")
        logger.info(f"🌍 Language: {detected_lang}")
        logger.info(f"✨ Enhanced: {enhanced_prompt[:80]}...")
        # ============================================================
        
        # ============================================================
        # 2. VÉRIFIER LE CACHE (avec prompt original)
        # ============================================================
        cached = await cache_service.get(
            prompt=request.prompt,  # Cache sur le prompt original
            model=request.model,
            width=width,
            height=height,
            steps=request.num_inference_steps
        )
        
        if cached:
            logger.info(f"✅ Cache HIT - Returning cached image")
            cache_hits.labels(model=request.model).inc()
            
            return ImageGenerationResponse(
                success=True,
                image_id=f"cached_{hash(request.prompt) % 1000000}",
                image_base64=cached["image_base64"],
                image_format="PNG",
                width=width,
                height=height,
                model=request.model,
                provider="cache",
                prompt=request.prompt,
                negative_prompt=request.negative_prompt,
                seed=request.seed,
                steps=request.num_inference_steps,
                guidance_scale=request.guidance_scale,
                generation_time_ms=cached["generation_time_ms"],
                cache_hit=True
            )
        
        cache_misses.labels(model=request.model).inc()
        logger.info(f"🔍 Cache MISS - Generating new image")
        # ============================================================
        
        # ============================================================
        # 3. GÉNÉRER L'IMAGE (avec prompt amélioré)
        # ============================================================
        start_time = time.time()
        
        result = await provider.generate(
            prompt=enhanced_prompt,  # ← Utiliser le prompt amélioré !
            model=request.model,
            width=width,
            height=height,
            num_inference_steps=request.num_inference_steps,
            guidance_scale=request.guidance_scale,
            negative_prompt=request.negative_prompt,
            seed=request.seed
        )
        
        generation_time_ms = (time.time() - start_time) * 1000
        generation_latency.labels(model=request.model).observe(generation_time_ms)
        generation_counter.labels(model=request.model, status='success').inc()
        
        # Encoder en base64
        image_base64 = b64encode(result.image_data).decode('utf-8')
        # ============================================================
        
        # ============================================================
        # 4. SAUVEGARDER DANS LE CACHE
        # ============================================================
        await cache_service.set(
            prompt=request.prompt,  # Sauvegarder avec le prompt original
            model=request.model,
            width=width,
            height=height,
            steps=request.num_inference_steps,
            image_base64=image_base64,
            generation_time_ms=generation_time_ms
        )
        
        logger.info(f"✅ Image generated in {generation_time_ms:.0f}ms and cached")
        # ============================================================
        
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
            detail={
                "error": "InternalServerError",
                "message": str(e)
            }
        )


@router.delete("/cache")
async def clear_cache(pattern: str = None):
    """
    Vide le cache Redis
    
    - Sans pattern: vide tout le cache
    - Avec pattern: vide seulement les clés correspondantes
    """
    await cache_service.clear(pattern)
    return {
        "message": "Cache cleared",
        "pattern": pattern if pattern else "all"
    }


@router.get("/cache/stats")
async def cache_stats():
    """
    Retourne les statistiques du cache
    """
    try:
        from prometheus_client import REGISTRY
        
        hits = 0
        misses = 0
        
        for metric in REGISTRY.collect():
            if metric.name == 'image_cache_hits_total':
                for sample in metric.samples:
                    hits = int(sample.value)
            if metric.name == 'image_cache_misses_total':
                for sample in metric.samples:
                    misses = int(sample.value)
        
        return {
            "enabled": cache_service.enabled,
            "metrics": {
                "hits": hits,
                "misses": misses,
                "hit_ratio": round(hits / (hits + misses) * 100, 2) if (hits + misses) > 0 else 0
            }
        }
    except Exception as e:
        logger.error(f"Error getting cache stats: {e}")
        return {
            "enabled": cache_service.enabled,
            "metrics": {
                "hits": 0,
                "misses": 0,
                "hit_ratio": 0
            },
            "error": str(e)
        }


@router.post("/generate/image/edit")
async def edit_image(request: ImageEditRequest):
    """Édite une image (non implémenté)"""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail={"error": "NotImplementedError", "message": "Image editing not yet implemented"}
    )