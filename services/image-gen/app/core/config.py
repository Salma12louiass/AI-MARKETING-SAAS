"""
Configuration centrale - Image Generation Service
Charge les modèles depuis config/models.yaml
"""

import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any


class ModelConfig:
    """Gestion de la configuration des modèles"""

    def __init__(self, config_path: str = None):
        """Initialise la configuration

        Args:
            config_path: Chemin vers le fichier YAML (défaut: config/models.yaml)
        """
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "models.yaml"

        self.config_path = Path(config_path)
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Charge la configuration depuis le fichier YAML

        Returns:
            Dictionnaire de configuration
        """
        if not self.config_path.exists():
            raise FileNotFoundError(f"Fichier de configuration non trouvé: {self.config_path}")

        with open(self.config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def get_models(self) -> Dict[str, Any]:
        """Retourne tous les modèles disponibles

        Returns:
            Dictionnaire des modèles
        """
        return self.config.get('models', {})

    def get_model_info(self, model_id: str) -> Optional[Dict[str, Any]]:
        """Retourne les informations d'un modèle

        Args:
            model_id: Identifiant du modèle

        Returns:
            Informations du modèle ou None
        """
        models = self.get_models()
        return models.get(model_id)

    def get_model_provider(self, model_id: str) -> Optional[str]:
        """Retourne le provider d'un modèle

        Args:
            model_id: Identifiant du modèle

        Returns:
            Provider du modèle ou None
        """
        info = self.get_model_info(model_id)
        return info.get('provider') if info else None

    def get_fallback_models(self, model_id: str) -> List[str]:
        """Retourne la chaîne de fallback

        Args:
            model_id: Identifiant du modèle

        Returns:
            Liste des modèles de fallback
        """
        info = self.get_model_info(model_id)
        return info.get('fallback', []) if info else []

    def get_default_model(self) -> str:
        """Retourne le modèle par défaut

        Returns:
            Identifiant du modèle par défaut
        """
        return self.config.get('default', 'stable-diffusion-1.5')

    def get_supported_languages(self, model_id: str) -> List[str]:
        """Retourne les langues supportées par un modèle

        Args:
            model_id: Identifiant du modèle

        Returns:
            Liste des codes langue
        """
        info = self.get_model_info(model_id)
        return info.get('languages', ['EN']) if info else ['EN']

    def get_recommended_model_for_use_case(self, use_case: str) -> Optional[str]:
        """Retourne le modèle recommandé pour un cas d'usage

        Args:
            use_case: Cas d'usage (ex: 'product-photos', 'logos', 'social-media')

        Returns:
            Modèle recommandé ou None
        """
        recommendations = self.config.get('recommendations', {})
        return recommendations.get(use_case)
