"""
API v1 Endpoints - Prompt Engineering Service
Endpoints principaux pour l'optimisation et la gestion de prompts
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Optional
import logging

from app.models.requests import (
    PromptOptimizationRequest,
    TemplateGenerationRequest,
    ABTestRequest
)
from app.models.responses import (
    PromptOptimizationResponse,
    TemplateGenerationResponse,
    TemplatesListResponse,
    ABTestResult,
    HealthResponse
)
from app.services.prompt_engineering_service import PromptEngineeringService
from app.core.dependencies import get_prompt_service

logger = logging.getLogger(__name__)
router = APIRouter()

# Instance du service (à remplacer par dependency injection)
prompt_service = None


async def get_service():
    """Dependency injection pour le service"""
    global prompt_service
    if prompt_service is None:
        from app.providers.huggingface_provider import HuggingFacePromptProvider
        provider = HuggingFacePromptProvider()
        await provider.initialize()

        from app.services.prompt_engineering_service import PromptEngineeringService
        prompt_service = PromptEngineeringService(provider=provider)

        # Charger les templates
        await prompt_service.template_manager.load_templates()

    return prompt_service


@router.post(
    "/optimize",
    response_model=PromptOptimizationResponse,
    summary="Optimize a prompt",
    description="Optimise un prompt marketing pour améliorer sa qualité et son efficacité"
)
async def optimize_prompt(
    request: PromptOptimizationRequest,
    service: PromptEngineeringService = Depends(get_service)
):
    """
    Optimise un prompt existant

    Exemples d'utilisation :
    - Améliorer un prompt de génération de texte
    - Optimiser un prompt pour génération d'image
    - Rafiner un prompt pour génération de vidéo

    Niveaux d'optimisation :
    - basic : Correction simple
    - standard : Amélioration modérée
    - aggressive : Optimisation poussée
    """

    try:
        logger.info(f"Prompt optimization requested: {request.original_prompt[:50]}...")

        result = await service.optimize_prompt(
            prompt=request.original_prompt,
            content_type=request.content_type.value,
            target_audience=request.target_audience,
            goal=request.goal,
            language=request.language,
            optimization_level=request.optimization_level.value,
            brand_guidelines=request.brand_guidelines,
            context=request.context
        )

        return PromptOptimizationResponse(
            original_prompt=result.original_prompt,
            optimized_prompt=result.optimized_prompt,
            improvements=result.improvements,
            score=result.score,
            reasoning=result.reasoning,
            confidence=result.confidence,
            optimization_time_ms=result.optimization_time_ms,
            suggestions=result.suggestions,
            metadata=result.metadata
        )

    except Exception as e:
        logger.error(f"Prompt optimization failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Prompt optimization failed: {str(e)}"
        )


@router.post(
    "/generate/from-template",
    response_model=TemplateGenerationResponse,
    summary="Generate prompt from template",
    description="Génère un prompt marketing depuis un template éprouvé"
)
async def generate_from_template(
    request: TemplateGenerationRequest,
    service: PromptEngineeringService = Depends(get_service)
):
    """
    Génère un prompt depuis un template

    Templates disponibles :
    - social_media_instagram_carousel
    - email_welcome_sequence
    - product_description_ecommerce
    - video_script_product_demo
    - advertisement_facebook_ads
    """
    try:
        logger.info(f"Template generation requested: {request.template_id}")

        result = await service.generate_from_template(
            template_id=request.template_id,
            parameters=request.parameters,
            language=request.language,
            optimization_level=request.optimization_level.value
        )

        return TemplateGenerationResponse(
            template_id=request.template_id,
            generated_prompt=result["generated_prompt"],
            parameters_used=result["parameters"],
            quality_score="good",  # À calculer réellement
            generation_time_ms=500,  # À mesurer
            variations=[result["generated_prompt"]],  # À implémenter
            tips=["Use this prompt as a starting point", "Customize for your specific needs"],
            metadata=result
        )

    except Exception as e:
        logger.error(f"Template generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Template generation failed: {str(e)}"
        )


@router.post(
    "/ab-test/create",
    summary="Create A/B test",
    description="Crée un nouveau test A/B pour comparer deux prompts"
)
async def create_ab_test(
    request: ABTestRequest,
    service: PromptEngineeringService = Depends(get_service)
):
    """
    Crée un test A/B pour comparer l'efficacité de deux prompts

    Exemples d'utilisation :
    - Tester deux variantes de prompts pour Instagram
    - Comparer deux approches de génération de emails
    - Évaluer l'impact de différentes formulations

    Métriques possibles :
    - engagement_rate
    - conversion_rate
    - clickthrough_rate
    """
    try:
        test_id = await service.create_ab_test(
            prompt_a=request.prompt_a,
            prompt_b=request.prompt_b,
            content_type=request.content_type.value,
            test_name=request.test_name,
            min_sample_size=request.min_sample_size,
            success_metric=request.success_metric
        )

        return {
            "test_id": test_id,
            "status": "created",
            "message": f"A/B test '{request.test_name}' created successfully. Test ID: {test_id}"
        }

    except Exception as e:
        logger.error(f"A/B test creation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"A/B test creation failed: {str(e)}"
        )


@router.get(
    "/ab-test/{test_id}",
    summary="Get A/B test results",
    description="Retourne les résultats d'un test A/B"
)
async def get_ab_test_results(
    test_id: str,
    service: PromptEngineeringService = Depends(get_service)
):
    """
    Retourne les résultats d'un test A/B

    Args:
        test_id: ID du test

    Returns:
        Résultats du test (si complet) ou statut en cours
    """
    try:
        results = await service.get_ab_test_results(test_id)

        if not results:
            raise HTTPException(
                status_code=404,
                detail=f"A/B test {test_id} not found"
            )

        return results

    except Exception as e:
        logger.error(f"Failed to get A/B test results: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get A/B test results: {str(e)}"
        )


@router.get(
    "/templates",
    response_model=TemplatesListResponse,
    summary="List available templates",
    description="Liste tous les templates de prompts marketing disponibles"
)
async def list_templates(
    category: Optional[str] = None,
    service: PromptEngineeringService = Depends(get_service)
):
    """
    Retourne la liste des templates disponibles

    Filtres :
    - category : Filtrer par catégorie (social_media, email, etc.)
    """
    try:
        templates = await service.get_templates(category)
        categories = await service.get_all_categories()

        # Formater les templates pour la réponse
        formatted_templates = {}
        for template in templates:
            template_id = template.get("template_id", "")
            formatted_templates[template_id] = {
                "template_id": template_id,
                "name": template.get("name"),
                "category": template.get("category"),
                "description": template.get("description"),
                "parameters": template.get("parameters", []),
                "best_practices": template.get("best_practices", [])
            }

        return TemplatesListResponse(
            templates=formatted_templates,
            total=len(formatted_templates),
            categories=categories
        )

    except Exception as e:
        logger.error(f"Failed to list templates: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list templates: {str(e)}"
        )


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Vérifie si le service est fonctionnel"
)
async def health_check(
    service: PromptEngineeringService = Depends(get_service)
):
    """
    Health check du service
    """
    import time

    is_healthy = await service.health_check()

    return HealthResponse(
        status="healthy" if is_healthy else "unhealthy",
        service="prompt-engineering",
        version="1.0.0",
        templates_count=len(await service.get_templates()),
        cache_status="unknown",  # À implémenter
        uptime_seconds=time.time()
    )
