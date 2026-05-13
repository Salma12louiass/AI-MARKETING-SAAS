"""
API Endpoints v1
Text generation API endpoints
"""

from app.utils.language_detector import detect_language
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.responses import JSONResponse
from typing import List
import logging
import hashlib

from app.models.requests import TextGenerationRequest, ChatRequest
from app.models.responses import (
    TextGenerationResponse,
    ChatResponse,
    ModelsListResponse,
    ModelInfo,
    HealthResponse,
    ErrorResponse
)
from app.providers.huggingface_provider import HuggingFaceProvider
from app.services.cache_service import CacheService
from app.core.exceptions import TextGenerationException
from app.core.config import settings

logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Global cache instance (singleton pattern)
_cache_instance = None

# Dependency injection for cache
async def get_cache_service() -> CacheService:
    """
    Get CacheService instance (singleton pattern)
    
    Ensures a single Redis connection is reused across requests.
    """
    global _cache_instance
    
    if _cache_instance is None:
        _cache_instance = CacheService(redis_url=settings.REDIS_URL)
        initialized = await _cache_instance.initialize()
        if initialized:
            logger.info("Cache service initialized (Redis enabled)")
        else:
            logger.warning("Cache service failed to initialize, continuing without cache")
    
    return _cache_instance

# Dependency injection for providers
_huggingface_provider = None

async def get_huggingface_provider():
    """Get HuggingFace provider instance (singleton)"""
    global _huggingface_provider
    if _huggingface_provider is None:
        _huggingface_provider = HuggingFaceProvider()
        await _huggingface_provider.initialize()
    return _huggingface_provider

@router.post(
    "/generate/text",
    response_model=TextGenerationResponse,
    summary="Generate marketing text",
    description="Generate text using AI models optimized for CPU deployment",
    responses={
        200: {"description": "Text generated successfully"},
        400: {"description": "Invalid request"},
        500: {"description": "Generation failed"},
    }
)
async def generate_text(
    request: TextGenerationRequest,
    provider: HuggingFaceProvider = Depends(get_huggingface_provider),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Generate marketing text using AI models

    ## Features
    - **Multi-model support**: Phi-3, Llama 3, Mistral
    - **CPU-optimized**: 8-bit quantization for memory efficiency
    - **Multilingual**: Auto-detects language
    - **Fast generation**: Optimized for CPU performance
    - **Caching**: Results cached for 1 hour

    ## Example Request
    ```json
    {
        "prompt": "Generate a marketing email for summer shoe sale",
        "model": "phi-3-3.8b",
        "max_tokens": 500,
        "temperature": 0.7,
        "language": "fr"
    }
    ```

    ## Available Models
    - **phi-3-3.8b**: Fast, lightweight, multilingual (recommended)
    - **llama-3-8b**: High quality, long text, creative

    ## Returns
    Generated text with metadata (tokens, time, model used, cache status)
    """

    try:
        # Increment active requests counter
        active_requests.inc()

        # Detect language if set to 'auto'
        detected_lang = request.language
        if request.language == "auto" and request.prompt:
            detected_lang = detect_language(request.prompt)
            logger.info(f"Auto-detected language: {detected_lang} from prompt")

        logger.info(f"Text generation request: model={request.model}, language={detected_lang}")

        # Validate model is supported
        if not provider.supports_model(request.model):
            raise HTTPException(
                status_code=400,
                detail=f"Model {request.model} is not supported"
            )

        # Generate cache key (unique identifier for this request)
        # Pattern: gen:{model}:{prompt_hash}:{max_tokens}:{temperature}
        prompt_hash = hashlib.md5(request.prompt.encode()).hexdigest()[:16]
        cache_key = f"gen:{request.model}:{prompt_hash}:{request.max_tokens}:{request.temperature}"
        
        # Check cache first (if enabled)
        cached_result = None
        if settings.CACHE_ENABLED:
            cached_result = await cache.get(cache_key)
        if cached_result:
            logger.info(f"Cache HIT for {cache_key}")
            cache_hits_total.inc()  # ← Ajoute cette ligne
            response_data = TextGenerationResponse(
                text=cached_result["text"],
                model=cached_result["model"],
                provider=cached_result["provider"],
                tokens_used=cached_result["tokens_used"],
                generation_time_ms=cached_result["generation_time_ms"],
                cache_hit=True
            )
            return JSONResponse(
                content=response_data.dict(),
                headers={"X-Cache-Hit": "true"}
            )
        # Generate text (cache miss)
        result = await provider.generate(
            prompt=request.prompt,
            model=request.model,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            top_p=request.top_p,
            language=detected_lang  # ← Ajouter cette ligne
        )

        # Store in cache for future requests
        if settings.CACHE_ENABLED:
            await cache.set(
                cache_key,
                {
                    "text": result.text,
                    "model": result.model,
                    "provider": result.provider,
                    "tokens_used": result.tokens_used,
                    "generation_time_ms": result.generation_time_ms
                },
                ttl=settings.CACHE_TTL
            )
            # Record metrics
            generation_requests_total.labels(
                model=request.model, 
                language=detected_lang, 
                status="success"
            ).inc()
            generation_latency.labels(model=request.model).observe(result.generation_time_ms)
            tokens_generated_total.labels(model=request.model).inc(result.tokens_used)
            cache_misses_total.inc()
            logger.info(f"Cached result for {cache_key} (TTL: {settings.CACHE_TTL}s)")

        logger.info(f"Cache MISS for {cache_key}")
        response_data = TextGenerationResponse(
            text=result.text,
            model=result.model,
            provider=result.provider,
            tokens_used=result.tokens_used,
            generation_time_ms=result.generation_time_ms,
            cache_hit=False
        )
        return JSONResponse(
            content=response_data.dict(),
            headers={"X-Cache-Hit": "false"}
        )

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

    except TextGenerationException as e:
        logger.error(f"Generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
    
    finally:
            active_requests.dec()

@router.post(
    "/generate/chat",
    response_model=ChatResponse,
    summary="Chat with AI assistant",
    description="Conversational AI with context and history"
)
async def chat(
    request: ChatRequest,
    provider: HuggingFaceProvider = Depends(get_huggingface_provider)
):
    """
    Chat with AI assistant using conversation history

    ## Features
    - **Context-aware**: Maintains conversation history
    - **Multi-turn**: Supports back-and-forth conversations
    - **System prompts**: Set behavior with system messages

    ## Example Request
    ```json
    {
        "messages": [
            {"role": "system", "content": "You are a marketing assistant"},
            {"role": "user", "content": "What's a good slogan for a shoe brand?"},
            {"role": "assistant", "content": "Step into Comfort"},
            {"role": "user", "content": "Can you make it catchier?"}
        ],
        "model": "phi-3-3.8b",
        "temperature": 0.8
    }
    ```

    ## Returns
    Assistant's response with metadata
    """

    try:
        # Convert ChatMessage models to provider format
        from app.providers.base import ChatMessage as ProviderChatMessage

        messages = [
            ProviderChatMessage(role=msg.role, content=msg.content)
            for msg in request.messages
        ]

        # Generate response
        result = await provider.chat(
            messages=messages,
            model=request.model,
            max_tokens=request.max_tokens,
            temperature=request.temperature
        )

        return ChatResponse(
            text=result.text,
            model=result.model,
            tokens_used=result.tokens_used,
            generation_time_ms=result.generation_time_ms
        )

    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get(
    "/models",
    response_model=ModelsListResponse,
    summary="List available models",
    description="Get all available AI models with their specifications"
)
async def list_models(
    provider: HuggingFaceProvider = Depends(get_huggingface_provider)
):
    """
    List all available AI models

    Returns detailed information about each model:
    - Name and parameters
    - Memory requirements
    - Supported languages
    - Use cases and strengths

    ## Models Available
    - **Phi-3 3.8B**: Fast, lightweight, multilingual
    - **Llama 3 8B**: High quality, creative, long text
    - **Mistral 7B**: Balanced performance

    ## Returns
    Dictionary of models with their specifications
    """

    try:
        # Get available models from provider
        available_models = await provider.get_available_models()
        
        # Build models list
        models_list = []
        for model_id in available_models:
            info = await provider.get_model_info(model_id)
            models_list.append(ModelInfo(
                id=model_id,
                name=info.get("name", model_id),
                provider="huggingface",
                description=info.get("description", ""),
                languages=info.get("languages", []),
                max_tokens=info.get("context_length", 2048)
            ))
        
        return ModelsListResponse(
            models=models_list,
            count=len(models_list)
        )

    except Exception as e:
        logger.error(f"Error listing models: {e}")
        raise HTTPException(status_code=500, detail="Failed to list models")
@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Check if the service is running and models can be loaded"
)
async def health_check(
    provider: HuggingFaceProvider = Depends(get_huggingface_provider)
):
    """
    Health check endpoint

    Verifies:
    - Service is running
    - Provider is functional
    - Models can be loaded (if available)

    ## Returns
    Service health status
    """

    try:
        is_healthy = await provider.health_check()

        return HealthResponse(
            status="healthy" if is_healthy else "unhealthy",
            service="text-generation",
            version="1.0.0",
            models_loaded=len(provider.loaded_models)
        )

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            service="text-generation",
            version="1.0.0",
            models_loaded=0
        )

@router.get(
    "/",
    summary="Service information",
    description="Get information about the text generation service"
)
async def service_info():
    """
    Root endpoint with service information
    """
    return {
        "service": "AI Marketing Text Generation Service",
        "version": "1.0.0",
        "description": "Generate marketing content with open-source AI models",
        "endpoints": {
            "generate_text": "/api/v1/generate/text",
            "chat": "/api/v1/generate/chat",
            "models": "/api/v1/models",
            "health": "/api/v1/health",
            "cache_stats": "/api/v1/cache/stats",
            "docs": "/docs"
        },
        "models": ["phi-3-3.8b", "llama-3-8b", "mistral-7b"],
        "features": [
            "CPU-optimized",
            "Multilingual support",
            "Fast generation",
            "Easy model swapping",
            "Redis caching"
        ]
    }

@router.get(
    "/cache/stats",
    summary="Cache statistics",
    description="Get Redis cache statistics and status"
)
async def cache_stats(cache: CacheService = Depends(get_cache_service)):
    """
    Get cache statistics
    
    Returns:
    - Connection status
    - Memory usage
    - Number of cached items
    - Cache configuration
    """
    try:
        stats = await cache.get_stats()
        stats["cache_config"] = {
            "enabled": settings.CACHE_ENABLED,
            "ttl": settings.CACHE_TTL,
            "redis_url": settings.REDIS_URL.replace(":6379", ":XXXX")  # Hide port
        }
        return stats
    except Exception as e:
        logger.error(f"Failed to get cache stats: {e}")
        return {
            "error": str(e),
            "cache_config": {
                "enabled": settings.CACHE_ENABLED,
                "ttl": settings.CACHE_TTL
            }
        }
