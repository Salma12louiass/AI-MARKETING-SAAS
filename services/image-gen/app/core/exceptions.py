"""
Exceptions personnalisées - Image Generation Service
"""


class ImageGenerationError(Exception):
    """Exception de base pour la génération d'images"""

    def __init__(self, message: str, model: str = None, details: dict = None):
        """Initialise l'exception

        Args:
            message: Message d'erreur
            model: Modèle concerné
            details: Détails supplémentaires
        """
        self.message = message
        self.model = model
        self.details = details or {}
        super().__init__(self.message)


class ModelNotSupportedError(ImageGenerationError):
    """Le modèle n'est pas supporté"""

    pass


class ModelNotLoadedError(ImageGenerationError):
    """Le modèle n'est pas chargé"""

    pass


class ModelInitializationError(ImageGenerationError):
    """Erreur lors de l'initialisation du modèle"""

    pass


class GenerationTimeoutError(ImageGenerationError):
    """Timeout lors de la génération"""

    pass


class PromptValidationError(ImageGenerationError):
    """Erreur de validation du prompt"""

    pass


class InsufficientResourcesError(ImageGenerationError):
    """Ressources insuffisantes (CPU, RAM)"""

    pass


class ProviderUnavailableError(ImageGenerationError):
    """Provider non disponible"""

    pass


class ImageSaveError(ImageGenerationError):
    """Erreur lors de la sauvegarde de l'image"""

    pass
