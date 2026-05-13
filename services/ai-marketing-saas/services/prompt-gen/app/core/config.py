"""
Configuration du service Prompt Engineering
Centralise toutes les variables d'environnement et paramètres
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Configuration globale de l'application"""

    # Application
    APP_NAME: str = "Prompt Engineering Service"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8004

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]

    # Redis (Cache)
    REDIS_URL: str = "redis://localhost:6379/3"
    CACHE_TTL: int = 3600  # 1 heure

    # Templates Storage
    TEMPLATES_DIR: str = "./templates"
    TEMPLATES_VERSIONING: bool = True

    # LLM for Optimization
    DEFAULT_OPTIMIZER_MODEL: str = "phi-3-3.8b"
    OPTIMIZATION_TEMPERATURE: float = 0.7
    MAX_OPTIMIZATION_ITERATIONS: int = 3

    # A/B Testing
    AB_TESTING_ENABLED: bool = True
    MIN_SAMPLE_SIZE: int = 100  # Minimum pour résultats significatifs

    # Monitoring
    ENABLE_METRICS: bool = True
    PROMETHEUS_PORT: int = 8005

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    class Config:
        env_file = ".env"
        case_sensitive = True


# Instance globale des settings
settings = Settings()
