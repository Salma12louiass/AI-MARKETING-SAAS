"""
Pydantic Models for Request Validation
Modèles de validation des requêtes entrantes
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List
from enum import Enum


class VideoModel(str, Enum):
    """Modèles de génération vidéo disponibles"""
    ZOOMSCOPE_SMALL = "zeroscope-small"
    ZOOMSCOPE_MEDIUM = "zeroscope-medium"
    MODELSCOPE = "modelscope"
    ANIMATEDIFF = "animatediff"


class VideoStyle(str, Enum):
    """Styles de vidéo disponibles"""
    REALISTIC = "realistic"
    ANIMATED = "animated"
    CINEMATIC = "cinematic"
    CARTOON = "cartoon"
    ABSTRACT = "abstract"


class AspectRatio(str, Enum):
    """Formats d'aspect pour les vidéos"""
    SQUARE = "1:1"  # 1080x1080
    PORTRAIT = "9:16"  # 1080x1920 (TikTok, Reels, Shorts)
    LANDSCAPE = "16:9"  # 1920x1080 (YouTube)
    VERTICAL = "4:5"  # 1080x1350 (Instagram)


class VideoGenerationRequest(BaseModel):
    """Request modèle pour la génération de vidéo"""

    prompt: str = Field(
        ...,
        description="Description textuelle de la vidéo à générer",
        min_length=10,
        max_length=500
    )

    model: VideoModel = Field(
        default=VideoModel.ZOOMSCOPE_SMALL,
        description="Modèle IA à utiliser pour la génération"
    )

    style: VideoStyle = Field(
        default=VideoStyle.REALISTIC,
        description="Style de la vidéo générée"
    )

    aspect_ratio: AspectRatio = Field(
        default=AspectRatio.PORTRAIT,
        description="Format d'aspect de la vidéo"
    )

    duration: int = Field(
        default=4,
        ge=2,
        le=16,
        description="Durée de la vidéo en secondes (2-16s selon modèles)"
    )

    fps: int = Field(
        default=8,
        ge=8,
        le=24,
        description="Images par seconde (plus élevé = plus fluide mais plus lourd)"
    )

    negative_prompt: Optional[str] = Field(
        default=None,
        description="Ce qu'il faut éviter dans la vidéo (ex: 'blurry, distorted')"
    )

    language: str = Field(
        default="auto",
        description="Langue du prompt (auto pour détection automatique)"
    )

    seed: Optional[int] = Field(
        default=None,
        description="Seed pour la reproductibilité (même prompt = même vidéo)"
    )

    num_videos: int = Field(
        default=1,
        ge=1,
        le=4,
        description="Nombre de variantes à générer"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "A product showcase of a premium watch rotating on a marble surface with dramatic lighting",
                "model": "zeroscope-small",
                "style": "cinematic",
                "aspect_ratio": "9:16",
                "duration": 4,
                "fps": 8,
                "language": "en"
            }
        }


class VideoEditRequest(BaseModel):
    """Request pour l'édition de vidéo existante"""

    video_path: str = Field(
        ...,
        description="Chemin de la vidéo à éditer"
    )

    edit_prompt: str = Field(
        ...,
        description="Description des modifications à apporter",
        min_length=5,
        max_length=200
    )

    strength: float = Field(
        default=0.7,
        ge=0.1,
        le=1.0,
        description="Intensité de la modification (0.1 = léger, 1.0 = complet)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "video_path": "/output/videos/video_123.mp4",
                "edit_prompt": "Add warm lighting and make colors more vibrant",
                "strength": 0.7
            }
        }
