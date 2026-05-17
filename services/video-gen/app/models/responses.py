"""
Pydantic Models for Response Validation
Modèles de validation des réponses de l'API
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class VideoGenerationResponse(BaseModel):
    """Response après génération de vidéo réussie"""

    video_id: str = Field(..., description="ID unique de la vidéo générée")
    video_url: str = Field(..., description="URL de la vidéo générée")
    video_path: str = Field(..., description="Chemin local de la vidéo")

    model: str = Field(..., description="Modèle utilisé pour la génération")
    provider: str = Field(default="huggingface", description="Provider IA utilisé")

    duration: float = Field(..., description="Durée réelle de la vidéo (secondes)")
    fps: int = Field(..., description="Images par seconde")
    resolution: str = Field(..., description="Résolution de la vidéo (ex: 1080x1920)")
    size_mb: float = Field(..., description="Taille du fichier en MB")

    generation_time_ms: int = Field(..., description="Temps de génération en millisecondes")
    cache_hit: bool = Field(default=False, description="Si la vidéo venait du cache")

    metadata: Dict[str, Any] = Field(default_factory=dict, description="Métadonnées additionnelles")

    created_at: datetime = Field(default_factory=datetime.now, description="Timestamp de création")

    class Config:
        json_schema_extra = {
            "example": {
                "video_id": "vid_abc123",
                "video_url": "https://cdn.example.com/videos/vid_abc123.mp4",
                "video_path": "/output/videos/vid_abc123.mp4",
                "model": "zeroscope-small",
                "provider": "huggingface",
                "duration": 4.0,
                "fps": 8,
                "resolution": "576x1024",
                "size_mb": 12.5,
                "generation_time_ms": 45000,
                "cache_hit": False,
                "metadata": {},
                "created_at": "2024-01-01T00:00:00"
            }
        }


class VideoInfo(BaseModel):
    """Informations sur un modèle vidéo"""

    name: str = Field(..., description="Nom du modèle")
    parameters: str = Field(..., description="Nombre de paramètres")
    max_duration: int = Field(..., description="Durée maximale en secondes")
    resolution: str = Field(..., description="Résolution supportée")
    memory_required: str = Field(..., description="Mémoire requise")
    avg_generation_time: str = Field(..., description="Temps moyen de génération")
    strengths: List[str] = Field(..., description="Points forts du modèle")
    use_cases: List[str] = Field(..., description="Cas d'usage recommandés")


class ModelsListResponse(BaseModel):
    """Response pour la liste des modèles disponibles"""

    models: Dict[str, VideoInfo] = Field(..., description="Dictionnaire des modèles disponibles")
    default: str = Field(default="zeroscope-small", description="Modèle par défaut")
    total: int = Field(..., description="Nombre total de modèles")


class HealthResponse(BaseModel):
    """Response pour le health check"""

    status: str = Field(..., description="Statut du service: healthy/unhealthy")
    service: str = Field(default="video-generation", description="Nom du service")
    version: str = Field(..., description="Version du service")

    models_loaded: List[str] = Field(default_factory=list, description="Modèles chargés en mémoire")
    cache_status: str = Field(default="unknown", description="Statut du cache Redis")

    uptime_seconds: float = Field(..., description="Temps depuis démarrage (secondes)")


class ErrorResponse(BaseModel):
    """Response pour les erreurs"""

    error: str = Field(..., description="Type d'erreur")
    detail: str = Field(..., description="Détail de l'erreur")
    status_code: int = Field(..., description="Code HTTP")