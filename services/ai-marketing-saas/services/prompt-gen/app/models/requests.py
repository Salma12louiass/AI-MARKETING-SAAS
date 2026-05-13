"""
Pydantic Models for Request Validation
Modèles de validation des requêtes entrantes
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from enum import Enum


class ContentType(str, Enum):
    """Types de contenu pour optimisation de prompts"""
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    EMAIL = "email"
    SOCIAL_MEDIA = "social_media"
    ADVERTISEMENT = "advertisement"


class OptimizationLevel(str, Enum):
    """Niveaux d'optimisation"""
    BASIC = "basic"           # Correction simple
    STANDARD = "standard"     # Amélioration modérée
    AGGRESSIVE = "aggressive" # Optimisation poussée


class PromptOptimizationRequest(BaseModel):
    """Request pour l'optimisation de prompt"""

    original_prompt: str = Field(
        ...,
        description="Prompt original à optimiser",
        min_length=5,
        max_length=2000
    )

    content_type: ContentType = Field(
        default=ContentType.TEXT,
        description="Type de contenu cible"
    )

    target_audience: Optional[str] = Field(
        default=None,
        description="Audience cible (ex: 'professionals 25-45')"
    )

    goal: Optional[str] = Field(
        default=None,
        description="Objectif spécifique (ex: 'maximiser les conversions')"
    )

    language: str = Field(
        default="auto",
        description="Langue du prompt (auto pour détection)"
    )

    optimization_level: OptimizationLevel = Field(
        default=OptimizationLevel.STANDARD,
        description="Niveau d'optimisation souhaité"
    )

    brand_guidelines: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Guidelines de marque (tone, style, interdits)"
    )

    context: Optional[str] = Field(
        default=None,
        description="Contexte additionnel pour l'optimisation"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "original_prompt": "Generate a product description for running shoes",
                "content_type": "text",
                "target_audience": "fitness enthusiasts aged 25-40",
                "goal": "maximize conversions",
                "language": "en",
                "optimization_level": "standard"
            }
        }


class TemplateGenerationRequest(BaseModel):
    """Request pour générer un prompt depuis template"""

    template_id: str = Field(
        ...,
        description="ID du template à utiliser"
    )

    parameters: Dict[str, Any] = Field(
        ...,
        description="Paramètres pour remplir le template"
    )

    language: str = Field(
        default="auto",
        description="Langue de sortie"
    )

    optimization_level: OptimizationLevel = Field(
        default=OptimizationLevel.BASIC,
        description="Niveau d'optimisation"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "template_id": "social_media_instagram_carousel",
                "parameters": {
                    "product": "luxury watch",
                    "brand": "Rolex",
                    "target_audience": "affluent buyers"
                },
                "language": "en"
            }
        }


class ABTestRequest(BaseModel):
    """Request pour créer un test A/B"""

    prompt_a: str = Field(
        ...,
        description="Première version du prompt"
    )

    prompt_b: str = Field(
        ...,
        description="Deuxième version du prompt"
    )

    content_type: ContentType = Field(
        ...,
        description="Type de contenu à tester"
    )

    test_name: str = Field(
        ...,
        description="Nom du test A/B"
    )

    min_sample_size: int = Field(
        default=100,
        ge=10,
        le=10000,
        description="Taille d'échantillon minimum"
    )

    success_metric: str = Field(
        default="engagement_rate",
        description="Métrique de succès (engagement, conversion, etc.)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "prompt_a": "Generate a catchy Instagram caption",
                "prompt_b": "Create an engaging Instagram post",
                "content_type": "social_media",
                "test_name": "Instagram A/B Test",
                "min_sample_size": 100,
                "success_metric": "engagement_rate"
            }
        }
