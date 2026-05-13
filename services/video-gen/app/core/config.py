"""
Configuration du service Video Generation
Centralise toutes les variables d'environnement et paramètres
"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Configuration globale de l'application"""

    # Application
    APP_NAME: str = "Video Generation Service"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8003

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]

    # Redis (Cache)
    REDIS_URL: str = "redis://localhost:6379/2"
    CACHE_TTL: int = 86400  # 24 heures pour les vidéos

    # Model Storage
    MODELS_DIR: str = "./models"
    MODEL_CACHE_SIZE: int = 1  # Nombre max de modèles en mémoire (vidéo = lourd)

    # Video Storage
    VIDEO_OUTPUT_DIR: str = "./output/videos"
    MAX_VIDEO_DURATION: int = 60  # secondes
    MAX_VIDEO_SIZE_MB: int = 100

    # Performance
    MAX_CONCURRENT_GENERATIONS: int = 2  # CPU-only : limiter sévèrement
    GENERATION_TIMEOUT: int = 300  # 5 minutes max par génération

    # HuggingFace
    HUGGINGFACE_TOKEN: str = ""
    HF_CACHE_DIR: str = "./models/huggingface"

    # Monitoring
    ENABLE_METRICS: bool = True
    PROMETHEUS_PORT: int = 8004

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # json ou text

    class Config:
        env_file = ".env"
        case_sensitive = True


# Instance globale des settings
settings = Settings()
