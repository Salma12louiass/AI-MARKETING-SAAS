"""
Dependencies - Dependency Injection
Fournit les instances de services pour l'injection de dépendances FastAPI
"""

from functools import lru_cache
from typing import AsyncGenerator

from app.core.config import settings
from app.providers.base import BasePromptProvider
from app.providers.huggingface_provider import HuggingFacePromptProvider
from app.services.prompt_engineering_service import PromptEngineeringService


# Singleton instances
_prompt_provider: BasePromptProvider = None
_prompt_service: PromptEngineeringService = None


async def get_prompt_provider() -> AsyncGenerator[BasePromptProvider, None]:
    """
    Retourne une instance du provider de prompts

    Yields:
        BasePromptProvider: Provider configuré
    """
    global _prompt_provider

    if _prompt_provider is None:
        # Configuration du provider basée sur les settings
        _prompt_provider = HuggingFacePromptProvider(
            model_name=settings.default_optimizer_model,
            temperature=settings.optimization_temperature,
            max_iterations=settings.max_optimization_iterations
        )
        await _prompt_provider.initialize()

    yield _prompt_provider


async def get_prompt_service(
    provider: BasePromptProvider = None
) -> AsyncGenerator[PromptEngineeringService, None]:
    """
    Retourne une instance du service d'ingénierie de prompts

    Args:
        provider: Provider optionnel (sinon utilise get_prompt_provider)

    Yields:
        PromptEngineeringService: Service configuré
    """
    global _prompt_service

    if _prompt_service is None:
        if provider is None:
            # Récupérer le provider par défaut
            async for p in get_prompt_provider():
                provider = p
                break

        _prompt_service = PromptEngineeringService(provider=provider)

        # Charger les templates
        await _prompt_service.template_manager.load_templates()

    yield _prompt_service


@lru_cache()
def get_settings():
    """Retourne les settings (cached)"""
    return settings


async def close_services():
    """Ferme toutes les connexions et libère les ressources"""
    global _prompt_provider, _prompt_service

    if _prompt_provider:
        await _prompt_provider.cleanup()
        _prompt_provider = None

    _prompt_service = None
