"""
Interface Strategy Pattern pour Providers IA - Génération de Vidéos
Permet de permuter facilement entre modèles et APIs
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any, List
from enum import Enum


class VideoResolution(Enum):
    """Résolutions de vidéo standard pour différents formats"""
    SQUARE_720 = (720, 720)
    SQUARE_1080 = (1080, 1080)
    PORTRAIT_SD = (576, 1024)     # Zeroscope small
    PORTRAIT_HD = (1080, 1920)    # Social media standard
    LANDSCAPE_SD = (1024, 576)
    LANDSCAPE_HD = (1920, 1080)   # YouTube standard
    VERTICAL = (1080, 1350)       # Instagram feed


class VideoStyle(Enum):
    """Styles de vidéo prédéfinis"""
    REALISTIC = "realistic"
    CINEMATIC = "cinematic"
    ANIMATED = "animated"
    CARTOON = "cartoon"
    ABSTRACT = "abstract"


@dataclass
class VideoGenerationResult:
    """
    Résultat de génération vidéo standardisé

    Cette classe garantit que tous les providers retournent des résultats
    dans le même format, permettant de permuter facilement les providers.

    Attributes:
        video_path: Chemin local vers la vidéo générée
        video_url: URL publique de la vidéo
        model: Modèle utilisé
        provider: Provider utilisé
        duration_sec: Durée de la vidéo en secondes
        fps: Images par seconde
        resolution: Résolution (ex: "1080x1920")
        size_mb: Taille du fichier en MB
        generation_time_ms: Temps de génération en millisecondes
        cache_hit: Si provenant du cache
        metadata: Métadonnées additionnelles (provider-specific)
    """
    video_path: str
    video_url: str
    model: str
    provider: str
    duration_sec: float
    fps: int
    resolution: str
    size_mb: float
    generation_time_ms: int
    cache_hit: bool = False
    metadata: Dict[str, Any] = None

    def to_dict(self) -> Dict[str, Any]:
        """
        Convertit en dictionnaire sérialisable en JSON

        Returns:
            Dictionnaire avec toutes les informations
        """
        data = asdict(self)
        data['video_size'] = f"{self.resolution}"
        return data


@dataclass
class VideoEditResult:
    """
    Résultat d'édition vidéo standardisé
    """
    video_path: str
    video_url: str
    original_prompt: str
    edit_prompt: str
    strength: float
    generation_time_ms: int
    metadata: Dict[str, Any] = None


@dataclass
class ModelInfo:
    """
    Informations détaillées sur un modèle vidéo
    """
    model_id: str
    name: str
    parameters: str                # Ex: "3.5B", "860M"
    max_duration: int              # Durée maximale en secondes
    resolution: str                # Résolution supportée
    memory_required: str           # Ex: "16GB RAM"
    avg_generation_time: str       # Ex: "30-60s"
    strengths: List[str]           # Points forts du modèle
    use_cases: List[str]           # Cas d'usage recommandés
    languages: List[str] = None    # Langues supportées


class BaseVideoProvider(ABC):
    """
    Interface abstraite pour tous les providers de génération vidéo

    Cette interface utilise le Strategy Pattern pour permettre de permuter
    facilement entre différents modèles ou APIs hébergées.

    EXEMPLE D'UTILISATION:

        # 1. Modèle Open Source (HuggingFace)
        provider = HuggingFaceVideoProvider()
        result = await provider.generate(
            prompt="Product showcase of luxury watch",
            model="zeroscope-small",
            duration=4,
            fps=8,
            aspect_ratio="9:16"
        )

        # 2. API Hébergée (RunwayML)
        provider = RunwayMLVideoProvider()
        result = await provider.generate(
            prompt="Product showcase of luxury watch",
            model="gen2",
            duration=4,
            fps=8,
            aspect_ratio="9:16"
        )

        # 3. API Hébergée (Pika Labs)
        provider = PikaLabsVideoProvider()
        result = await provider.generate(
            prompt="Product showcase of luxury watch",
            model="pika-1",
            duration=4,
            fps=8,
            aspect_ratio="9:16"
        )

    Dans tous les cas, le résultat est une VideoGenerationResult avec le même format !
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

        Cette méthode est appelée au démarrage du service.
        Chargez ici les modèles, setup les API clients, etc.

        Raises:
            ModelInitializationError: Si l'initialisation échoue

        Example:
            # Pour HuggingFace Provider
            async def initialize(self):
                # Download models if needed
                # Setup tokenizer
                # Load config
                pass

            # Pour RunwayML Provider
            async def initialize(self):
                # Setup API client
                # Validate API key
                # Check account limits
                pass
        """
        pass

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        model: str,
        duration: int = 4,
        fps: int = 8,
        aspect_ratio: str = "9:16",
        style: str = "realistic",
        negative_prompt: Optional[str] = None,
        seed: Optional[int] = None,
        **kwargs
    ) -> VideoGenerationResult:
        """
        Génère une vidéo à partir d'un prompt texte

        Args:
            prompt: Description de la vidéo souhaitée
            model: Identifiant du modèle à utiliser
            duration: Durée en secondes (2-16 selon modèles)
            fps: Images par seconde (plus élevé = plus fluide)
            aspect_ratio: Format d'aspect (ex: "9:16", "16:9", "1:1")
            style: Style de la vidéo (realistic, cinematic, animated, etc.)
            negative_prompt: Ce qu'il faut éviter dans la vidéo
            seed: Seed pour la reproductibilité (même prompt = même vidéo)
            **kwargs: Paramètres supplémentaires spécifiques au provider

        Returns:
            VideoGenerationResult avec la vidéo générée et métadonnées

        Raises:
            ModelNotSupportedError: Si le modèle n'est pas supporté
            PromptValidationError: Si le prompt est invalide
            GenerationTimeoutError: Si la génération prend trop de temps
            InsufficientResourcesError: Si pas assez de mémoire/CPU

        Example:
            result = await provider.generate(
                prompt="A luxury watch rotating on marble surface with dramatic lighting",
                model="zeroscope-small",
                duration=4,
                fps=8,
                aspect_ratio="9:16",
                style="cinematic"
            )

            print(f"Video generated: {result.video_path}")
            print(f"Size: {result.size_mb} MB")
            print(f"Time: {result.generation_time_ms} ms")
        """
        pass

    @abstractmethod
    async def edit_video(
        self,
        video_path: str,
        edit_prompt: str,
        strength: float = 0.7,
        **kwargs
    ) -> VideoEditResult:
        """
        Édite une vidéo existante

        Args:
            video_path: Chemin de la vidéo source
            edit_prompt: Description des modifications souhaitées
            strength: Intensité de la modification (0.1 = léger, 1.0 = complet)
            **kwargs: Paramètres supplémentaires

        Returns:
            VideoEditResult avec la vidéo modifiée

        Example:
            result = await provider.edit_video(
                video_path="/output/videos/vid_123.mp4",
                edit_prompt="Add warm lighting and make colors more vibrant",
                strength=0.7
            )
        """
        pass

    @abstractmethod
    def supports_model(self, model: str) -> bool:
        """
        Vérifie si ce provider supporte le modèle spécifié

        Args:
            model: Identifiant du modèle (ex: "zeroscope-small", "gen2")

        Returns:
            True si le modèle est supporté par ce provider, False sinon

        Example:
            if provider.supports_model("zeroscope-small"):
                # Use this provider
            else:
                # Try another provider
        """
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """
        Vérifie si le provider est fonctionnel

        Returns:
            True si le provider fonctionne correctement, False sinon

        Example:
            is_healthy = await provider.health_check()
            if not is_healthy:
                logger.warning("Provider is unhealthy, using fallback")
        """
        pass

    @abstractmethod
    async def get_model_info(self, model: str) -> ModelInfo:
        """
        Retourne les informations détaillées d'un modèle

        Args:
            model: Identifiant du modèle

        Returns:
            ModelInfo avec les détails complets du modèle

        Raises:
            ModelNotSupportedError: Si le modèle n'est pas supporté

        Example:
            info = await provider.get_model_info("zeroscope-small")
            print(f"Model: {info.name}")
            print(f"Parameters: {info.parameters}")
            print(f"Max duration: {info.max_duration}s")
            print(f"Use cases: {info.use_cases}")
        """
        pass

    async def get_available_models(self) -> List[str]:
        """
        Retourne la liste de tous les modèles supportés par ce provider

        Returns:
            Liste des identifiants de modèles

        Example:
            models = await provider.get_available_models()
            for model in models:
                print(f"Available: {model}")
        """
        # Default implementation - can be overridden
        return []

    async def cleanup(self) -> None:
        """
        Nettoie les ressources (modèles en mémoire, connexions API)

        À appeler avant de fermer le service ou de décharger un provider
        """
        self.loaded_models.clear()
        self._initialized = False
