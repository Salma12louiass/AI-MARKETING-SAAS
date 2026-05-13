"""
Interface Strategy Pattern pour Providers IA - Optimisation de Prompts
Permet de permuter facilement entre modèles et APIs d'optimisation
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict
from typing import List, Optional, Dict, Any
from enum import Enum


class OptimizationTechnique(Enum):
    """Techniques d'optimisation disponibles"""
    BASIC_CORRECTION = "basic_correction"
    CONTEXTUAL_ENHANCEMENT = "contextual_enhancement"
    AUDIENCE_TARGETING = "audience_targeting"
    EMOTIONAL_APPEAL = "emotional_appeal"
    SPECIFICITY_INCREASE = "specificity_increase"
    STRUCTURE_IMPROVEMENT = "structure_improvement"


@dataclass
class PromptOptimizationResult:
    """
    Résultat d'optimisation de prompt standardisé

    Cette classe garantit que tous les providers retournent des résultats
    dans le même format, permettant de permuter facilement les providers.
    """
    original_prompt: str
    optimized_prompt: str
    provider: str
    model: str

    improvements: List[str]
    score: str  # excellent, good, moderate, needs_improvement
    confidence: float  # 0.0 à 1.0

    reasoning: str
    optimization_time_ms: int

    suggestions: List[str] = None
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.suggestions is None:
            self.suggestions = []
        if self.metadata is None:
            self.metadata = {}

    def to_dict(self) -> Dict[str, Any]:
        """Convertit en dictionnaire sérialisable en JSON"""
        data = asdict(self)
        return data


class BasePromptProvider(ABC):
    """
    Interface abstraite pour tous les providers d'optimisation de prompts

    Cette interface utilise le Strategy Pattern pour permettre de permuter
    facilement entre différents modèles ou APIs hébergées.

    EXEMPLE D'UTILISATION:

        # 1. Modèle Open Source (HuggingFace)
        provider = HuggingFacePromptProvider()
        result = await provider.optimize(prompt="...")

        # 2. API Hébergée (OpenAI)
        provider = OpenAIPromptProvider(api_key="...")
        result = await provider.optimize(prompt="...")

    Dans tous les cas, le résultat est une PromptOptimizationResult !
    """

    def __init__(self):
        """Initialise le provider"""
        self.device = None
        self.loaded_models = {}
        self._initialized = False

    @abstractmethod
    async def initialize(self) -> None:
        """
        Initialise le provider et charge les dépendances

        Raises:
            ModelInitializationError: Si l'initialisation échoue
        """
        pass

    @abstractmethod
    async def optimize(
        self,
        prompt: str,
        content_type: str = "text",
        target_audience: Optional[str] = None,
        goal: Optional[str] = None,
        language: str = "auto",
        optimization_level: str = "standard",
        brand_guidelines: Optional[Dict[str, Any]] = None,
        context: Optional[str] = None,
        **kwargs
    ) -> PromptOptimizationResult:
        """
        Optimise un prompt existant

        Args:
            prompt: Prompt original à optimiser
            content_type: Type de contenu cible
            target_audience: Audience cible
            goal: Objectif spécifique
            language: Langue du prompt
            optimization_level: Niveau d'optimisation (basic, standard, aggressive)
            brand_guidelines: Guidelines de marque
            context: Contexte additionnel
            **kwargs: Paramètres supplémentaires

        Returns:
            PromptOptimizationResult avec prompt optimisé et métadonnées

        Raises:
            PromptValidationError: Si le prompt est invalide
            OptimizationTimeoutError: Si l'optimisation prend trop de temps
        """
        pass

    @abstractmethod
    async def analyze_prompt(self, prompt: str) -> Dict[str, Any]:
        """
        Analyse un prompt et retourne des métriques

        Args:
            prompt: Prompt à analyser

        Returns:
            Dictionnaire avec métriques d'analyse:
            {
                "quality_score": float,
                "clarity": float,
                "specificity": float,
                "emotional_appeal": float,
                "target_audience_clear": bool,
                "call_to_action_present": bool,
                "length": int,
                "suggestions": List[str]
            }
        """
        pass

    @abstractmethod
    def supports_model(self, model: str) -> bool:
        """
        Vérifie si ce provider supporte le modèle spécifié

        Args:
            model: Identifiant du modèle

        Returns:
            True si le modèle est supporté, False sinon
        """
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """
        Vérifie si le provider est fonctionnel

        Returns:
            True si le provider fonctionne correctement, False sinon
        """
        pass

    @abstractmethod
    async def get_model_info(self, model: str) -> Dict[str, Any]:
        """
        Retourne les informations détaillées d'un modèle

        Args:
            model: Identifiant du modèle

        Returns:
            Dictionnaire avec informations du modèle
        """
        pass

    async def get_available_models(self) -> List[str]:
        """
        Retourne la liste de tous les modèles supportés par ce provider

        Returns:
            Liste des identifiants de modèles
        """
        # Default implementation - can be overridden
        return []

    async def cleanup(self) -> None:
        """
        Nettoie les ressources (modèles en mémoire, connexions API)
        """
        self.loaded_models.clear()
        self._initialized = False
