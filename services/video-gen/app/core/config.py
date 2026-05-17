"""
Configuration du service Video Generation
Centralise toutes les variables d'environnement et paramètres
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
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
    CACHE_ENABLED: bool = True

    # Model Storage
    MODELS_DIR: str = "./models"
    MODEL_CACHE_SIZE: int = 1

    # Video Storage
    VIDEO_OUTPUT_DIR: str = "./output/videos"
    MAX_VIDEO_DURATION: int = 60
    MAX_VIDEO_SIZE_MB: int = 100

    # Performance
    MAX_CONCURRENT_GENERATIONS: int = 2
    GENERATION_TIMEOUT: int = 600  # 10 minutes (AUGMENTÉ)

    # HuggingFace (optionnel)
    HUGGINGFACE_TOKEN: str = ""
    HF_CACHE_DIR: str = "./models/huggingface"
    USE_HUGGINGFACE_FALLBACK: bool = False

    # URLs des services
    IMAGE_GEN_URL: str = "http://localhost:8001"
    VOICE_GEN_URL: str = "http://localhost:8002"
    
    # Timeouts pour appels aux services (AUGMENTÉS)
    IMAGE_GEN_TIMEOUT: int = 300  # 5 minutes
    VOICE_GEN_TIMEOUT: int = 300  # 5 minutes

    # Video Animation Settings
    VIDEO_FPS: int = 24
    VIDEO_CODEC: str = "libx264"
    VIDEO_AUDIO_CODEC: str = "aac"
    
    # Animation effects
    ZOOM_AMOUNT: float = 0.1
    FADE_DURATION: float = 0.5

    # Provider selection
    VIDEO_PROVIDER: str = "marketing"  # "marketing", "simulation", "huggingface"
    
    # Monitoring
    ENABLE_METRICS: bool = True
    PROMETHEUS_PORT: int = 8004

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


# Instance globale des settings
settings = Settings()