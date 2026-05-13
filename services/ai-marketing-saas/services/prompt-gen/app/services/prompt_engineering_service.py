"""
Prompt Engineering Service
Service principal d'optimisation et de gestion de prompts
"""

import logging
from typing import Dict, Any, List, Optional

from app.providers.base import BasePromptProvider, PromptOptimizationResult
from app.services.template_manager import TemplateManager
from app.services.ab_testing_manager import ABTestingManager

logger = logging.getLogger(__name__)


class PromptEngineeringService:
    """
    Service principal d'optimisation et de gestion de prompts

    Responsabilités :
    - Optimiser les prompts utilisateurs
    - Gérer les templates marketing
    - Gérer les tests A/B
    - Fournir des recommandations
    """

    def __init__(
        self,
        provider: BasePromptProvider,
        templates_dir: str = "./templates"
    ):
        self.provider = provider
        self.template_manager = TemplateManager(templates_dir)
        self.ab_testing_manager = ABTestingManager()

        logger.info("PromptEngineeringService initialized")

    async def optimize_prompt(
        self,
        prompt: str,
        content_type: str = "text",
        target_audience: Optional[str] = None,
        goal: Optional[str] = None,
        language: str = "auto",
        optimization_level: str = "standard",
        brand_guidelines: Optional[Dict[str, Any]] = None,
        context: Optional[str] = None
    ) -> PromptOptimizationResult:
        """
        Optimise un prompt avec le provider

        Args:
            prompt: Prompt original à optimiser
            content_type: Type de contenu
            target_audience: Audience cible
            goal: Objectif
            language: Langue
            optimization_level: Niveau d'optimisation
            brand_guidelines: Guidelines de marque
            context: Contexte additionnel

        Returns:
            PromptOptimizationResult avec prompt optimisé
        """

        try:
            logger.info(f"Optimizing prompt for {content_type}: {prompt[:50]}...")

            # Utiliser le provider pour optimiser
            result = await self.provider.optimize(
                prompt=prompt,
                content_type=content_type,
                target_audience=target_audience,
                goal=goal,
                language=language,
                optimization_level=optimization_level,
                brand_guidelines=brand_guidelines,
                context=context
            )

            logger.info(f"Prompt optimized successfully: {result.score}")

            return result

        except Exception as e:
            logger.error(f"Prompt optimization failed: {e}")
            raise

    async def generate_from_template(
        self,
        template_id: str,
        parameters: Dict[str, Any],
        language: str = "auto",
        optimization_level: str = "basic"
    ) -> Dict[str, Any]:
        """
        Génère un prompt depuis un template avec option d'optimisation

        Args:
            template_id: ID du template
            parameters: Paramètres pour remplir le template
            language: Langue de sortie
            optimization_level: Niveau d'optimisation post-génération

        Returns:
            Dictionnaire avec prompt généré et métadonnées
        """
        try:
            # Générer depuis template
            generated_prompt = await self.template_manager.generate_from_template(
                template_id=template_id,
                parameters=parameters
            )

            if not generated_prompt:
                raise ValueError(f"Template {template_id} not found")

            # Optimiser si demandé
            if optimization_level != "none":
                result = await self.optimize_prompt(
                    prompt=generated_prompt,
                    content_type="template",
                    optimization_level=optimization_level
                )
                final_prompt = result.optimized_prompt
            else:
                final_prompt = generated_prompt

            # Retourner le résultat
            return {
                "template_id": template_id,
                "generated_prompt": final_prompt,
                "parameters": parameters,
                "optimized": optimization_level != "none",
                "language": language
            }

        except Exception as e:
            logger.error(f"Template generation failed: {e}")
            raise

    async def create_ab_test(
        self,
        prompt_a: str,
        prompt_b: str,
        content_type: str,
        test_name: str,
        min_sample_size: int = 100,
        success_metric: str = "engagement_rate"
    ) -> str:
        """
        Crée un nouveau test A/B

        Returns:
            ID du test créé
        """
        try:
            test_id = await self.ab_testing_manager.create_test(
                prompt_a=prompt_a,
                prompt_b=prompt_b,
                content_type=content_type,
                test_name=test_name,
                min_sample_size=min_sample_size,
                success_metric=success_metric
            )

            logger.info(f"A/B test created: {test_id}")

            return test_id

        except Exception as e:
            logger.error(f"A/B test creation failed: {e}")
            raise

    async def record_ab_test_result(
        self,
        test_id: str,
        variation: str,
        result: Dict[str, Any]
    ) -> bool:
        """
        Enregistre un résultat pour un test A/B

        Args:
            test_id: ID du test
            variation: "A" ou "B"
            result: Résultat à enregistrer

        Returns:
            True si enregistré avec succès
        """
        return await self.ab_testing_manager.record_result(
            test_id=test_id,
            variation=variation,
            result=result
        )

    async def get_ab_test_results(self, test_id: str) -> Optional[Dict[str, Any]]:
        """Retourne les résultats d'un test A/B"""
        return await self.ab_testing_manager.get_test_results(test_id)

    async def get_all_ab_tests(self) -> Dict[str, Dict[str, Any]]:
        """Retourne tous les tests A/B"""
        return await self.ab_testing_manager.get_all_tests()

    async def get_templates(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Retourne les templates disponibles

        Args:
            category: Filtrer par catégorie (optionnel)

        Returns:
            Liste des templates
        """
        if category:
            return await self.template_manager.get_templates_by_category(category)
        else:
            return list(self.template_manager.templates.values())

    async def get_template_info(self, template_id: str) -> Optional[Dict[str, Any]]:
        """Retourne les infos d'un template"""
        return await self.template_manager.get_template_info(template_id)

    async def get_all_categories(self) -> List[str]:
        """Retourne toutes les catégories de templates"""
        return await self.template_manager.get_all_categories()

    async def health_check(self) -> bool:
        """Vérifie si le service est fonctionnel"""
        try:
            # Vérifier le provider
            provider_healthy = await self.provider.health_check()

            return provider_healthy

        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False
