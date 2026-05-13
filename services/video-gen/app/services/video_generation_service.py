"""
Video Generation Service
Service principal de génération de vidéo
"""

import logging
from typing import Dict, Any

from app.providers.base import BaseVideoProvider, VideoGenerationResult

logger = logging.getLogger(__name__)


class VideoGenerationService:
    """
    Service principal de génération de vidéo

    Responsabilités :
    - Sélection du modèle selon le cas d'usage
    - Gestion du cache intelligent
    - Multilingue automatique
    - Métriques et monitoring
    """

    def __init__(self, provider: BaseVideoProvider):
        self.provider = provider
        logger.info("VideoGenerationService initialized")

    async def generate(
        self,
        prompt: str,
        model: str = "zeroscope-small",
        duration: int = 4,
        fps: int = 8,
        aspect_ratio: str = "9:16",
        style: str = "realistic",
        negative_prompt: str = None,
        language: str = "auto",
        seed: int = None,
        num_videos: int = 1
    ) -> VideoGenerationResult:
        """
        Génère une vidéo avec logique intelligente

        Features :
        - Sélection automatique du modèle
        - Détection automatique de la langue
        - Cache basé sur la similarité
        - Fallback automatique en cas d'erreur
        """

        # TODO: Implémenter cache Redis (similaire à text-gen)
        # TODO: Implémenter détection de langue
        # TODO: Implémenter amélioration automatique des prompts

        # Pour l'instant, déléguer au provider
        try:
            result = await self.provider.generate(
                prompt=prompt,
                model=model,
                duration=duration,
                fps=fps,
                aspect_ratio=aspect_ratio,
                style=style,
                negative_prompt=negative_prompt,
                seed=seed
            )

            logger.info(f"Video generated successfully: {result.video_path}")
            return result

        except Exception as e:
            logger.error(f"Video generation failed: {e}")

            # TODO: Implémenter fallback automatique
            # (ex: zeroscope-medium → zeroscope-small)
            raise

    async def get_available_models(self) -> Dict[str, Any]:
        """Retourne les modèles disponibles"""

        models = ["zeroscope-small", "zeroscope-medium", "modelscope", "animatediff"]

        model_info = {}
        for model in models:
            info = await self.provider.get_model_info(model)
            if info:
                model_info[model] = info

        return model_info

    async def health_check(self) -> bool:
        """Vérifie si le service est fonctionnel"""
        return await self.provider.health_check()
