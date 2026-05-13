"""
Interface Strategy Pattern pour Providers IA - Génération d'Images
Permet de permuter facilement entre modèles et APIs
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict
from typing import List, Optional, Dict, Any
from enum import Enum


class ImageSize(Enum):
    """Tailles d'image standard"""
    SQUARE_512 = (512, 512)
    SQUARE_768 = (768, 768)
    SQUARE_1024 = (1024, 1024)
    LANDSCAPE_S = (768, 512)
    LANDSCAPE_M = (1024, 768)
    LANDSCAPE_L = (1344, 768)
    PORTRAIT_S = (512, 768)
    PORTRAIT_M = (768, 1024)
    PORTRAIT_L = (768, 1344)


@dataclass
class ImageGenerationResult:
    """Résultat de génération d'image"""
    image_data: bytes              # Image en bytes (PNG, JPEG, etc.)
    image_format: str              # Format de l'image (PNG, JPEG)
    width: int                     # Largeur en pixels
    height: int                    # Hauteur en pixels
    model: str                     # Modèle utilisé
    provider: str                  # Provider utilisé
    prompt: str                    # Prompt original
    negative_prompt: Optional[str] = None  # Prompt négatif
    seed: Optional[int] = None     # Seed utilisé
    steps: int = 50                # Nombre d'étapes
    guidance_scale: float = 7.5    # Échelle de guidance
    generation_time_ms: int = 0    # Temps de génération en ms
    metadata: Dict[str, Any] = None  # Métadonnées supplémentaires

    def to_dict(self) -> Dict[str, Any]:
        """Convertit en dictionnaire

        Returns:
            Dictionnaire sérialisable
        """
        data = asdict(self)
        # Retirer image_data car trop volumineux pour le JSON
        data.pop('image_data', None)
        data['image_size'] = f"{self.width}x{self.height}"
        return data


@dataclass
class ImageEditResult:
    """Résultat d'édition d'image"""
    image_data: bytes              # Image modifiée en bytes
    image_format: str
    width: int
    height: int
    model: str
    provider: str
    original_prompt: str
    edit_prompt: str
    generation_time_ms: int = 0
    metadata: Dict[str, Any] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convertit en dictionnaire"""
        data = asdict(self)
        data.pop('image_data', None)
        data['image_size'] = f"{self.width}x{self.height}"
        return data


@dataclass
class ModelInfo:
    """Informations sur un modèle"""
    model_id: str
    name: str
    parameters: str                # Ex: "3.5B", "860M"
    image_size: List[tuple]        # Tailles supportées
    default_size: tuple
    strengths: List[str]
    use_cases: List[str]
    memory_required: str
    avg_generation_time: str       # Ex: "5-10s"


class BaseImageProvider(ABC):
    """Interface abstraite pour les providers de génération d'images

    Cette interface utilise le Strategy Pattern pour permettre de permuter
    facilement entre différents modèles ou APIs hébergées.
    """

    def __init__(self):
        """Initialise le provider"""
        self.device = None
        self.loaded_models = {}
        self._initialized = False

    @abstractmethod
    async def initialize(self) -> None:
        """Initialise le provider et charge les dépendances

        Raises:
            ModelInitializationError: Si l'initialisation échoue
        """
        pass

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        model: str,
        width: int = 768,
        height: int = 768,
        num_inference_steps: int = 50,
        guidance_scale: float = 7.5,
        negative_prompt: str = None,
        seed: int = None,
        **kwargs
    ) -> ImageGenerationResult:
        """Génère une image à partir d'un prompt

        Args:
            prompt: Description de l'image souhaitée
            model: Identifiant du modèle à utiliser
            width: Largeur de l'image
            height: Hauteur de l'image
            num_inference_steps: Nombre d'étapes de diffusion
            guidance_scale: Échelle de guidance (plus élevé = plus proche du prompt)
            negative_prompt: Ce qu'il faut éviter dans l'image
            seed: Seed pour la reproductibilité
            **kwargs: Paramètres supplémentaires

        Returns:
            ImageGenerationResult avec l'image générée

        Raises:
            ModelNotSupportedError: Si le modèle n'est pas supporté
            PromptValidationError: Si le prompt est invalide
            GenerationTimeoutError: Si la génération prend trop de temps
        """
        pass

    @abstractmethod
    async def edit_image(
        self,
        image_data: bytes,
        edit_prompt: str,
        model: str,
        mask_data: bytes = None,
        **kwargs
    ) -> ImageEditResult:
        """Édite une image existante

        Args:
            image_data: Image originale en bytes
            edit_prompt: Description des modifications
            model: Modèle à utiliser
            mask_data: Masque optionnel pour les régions à modifier
            **kwargs: Paramètres supplémentaires

        Returns:
            ImageEditResult avec l'image modifiée
        """
        pass

    @abstractmethod
    def supports_model(self, model: str) -> bool:
        """Vérifie si un modèle est supporté

        Args:
            model: Identifiant du modèle

        Returns:
            True si le modèle est supporté
        """
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Vérifie la santé du provider

        Returns:
            True si le provider est fonctionnel
        """
        pass

    @abstractmethod
    def get_model_info(self, model: str) -> ModelInfo:
        """Retourne les informations sur un modèle

        Args:
            model: Identifiant du modèle

        Returns:
            ModelInfo avec les détails du modèle

        Raises:
            ModelNotSupportedError: Si le modèle n'est pas supporté
        """
        pass

    async def cleanup(self) -> None:
        """Nettoie les ressources (modèles en mémoire)

        À appeler avant de fermer le service
        """
        self.loaded_models.clear()
        self._initialized = False
