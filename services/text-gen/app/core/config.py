"""
Configuration Management
Centralized configuration for the Text Generation Service
"""

import os
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings  # ✅ Nouvel import
import yaml

class Settings(BaseSettings):
    """
    Application settings with environment variable support
    """

    # Application
    APP_NAME: str = "AI Marketing Text Generation Service"
    DEBUG: bool = Field(default=False, env="DEBUG")
    VERSION: str = "1.0.0"

    # Server
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")

    # CORS
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173"],
        env="CORS_ORIGINS"
    )

    # Redis (Cache)
    REDIS_URL: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    CACHE_TTL: int = Field(default=3600, env="CACHE_TTL")  # 1 hour
    CACHE_ENABLED: bool = Field(default=True, env="CACHE_ENABLED")

    # Models
    MODELS_CONFIG_PATH: str = Field(
        default="config/models.yaml",
        env="MODELS_CONFIG_PATH"
    )
    MODELS_DIR: str = Field(default="./models", env="MODELS_DIR")

    # HuggingFace
    HF_TOKEN: str = Field(default="", env="HF_TOKEN")
    HF_CACHE_DIR: str = Field(default="./models", env="HF_CACHE_DIR")

    # Performance (CPU-only)
    MAX_CONCURRENT_REQUESTS: int = Field(default=5, env="MAX_CONCURRENT_REQUESTS")
    REQUEST_TIMEOUT: int = Field(default=30, env="REQUEST_TIMEOUT")  # seconds
    MODEL_CACHE_SIZE: int = Field(default=2, env="MODEL_CACHE_SIZE")

    # Logging
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FORMAT: str = Field(default="json", env="LOG_FORMAT")

    HF_HOME: str = Field("./models", env="HF_HOME")
    
    class Config:
        env_file = ".env"
        case_sensitive = True

class ModelConfig:
    """
    Model configuration from YAML file
    """

    def __init__(self, config_path: str = "config/models.yaml"):
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> dict:
        """Load configuration from YAML file"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            # Return default config if file not found
            return self._get_default_config()

    def _get_default_config(self) -> dict:
        """Return default configuration"""
        return {
            "models": {
                "phi-3-3.8b": {
                    "name": "Phi-3 Mini (3.8B)",  # ✅ Ajouté pour le test
                    "provider": "huggingface",
                    "model_id": "microsoft/Phi-3-mini-4k-instruct",
                    "parameters": {
                        "max_tokens": 2048,
                        "temperature": 0.7,
                        "top_p": 0.9
                    },
                    "requirements": {
                        "memory": "8GB RAM",
                        "cpu_cores": 4
                    },
                    "languages": ["FR", "EN", "ES", "DE", "IT"],
                    "use_cases": ["marketing_copy", "social_media", "emails"]
                },
                "phi-3-14b": {
                    "name": "Phi-3 Medium (14B)",  # ✅ Ajouté
                    "provider": "huggingface",
                    "model_id": "microsoft/Phi-3-medium-4k-instruct",
                    "parameters": {
                        "max_tokens": 4096,
                        "temperature": 0.7,
                        "top_p": 0.9
                    },
                    "requirements": {
                        "memory": "16GB RAM",
                        "cpu_cores": 8
                    },
                    "languages": ["FR", "EN", "ES", "DE", "IT"],
                    "use_cases": ["marketing_copy", "social_media", "emails"]
                },
                "llama-3-8b": {
                    "name": "Llama 3 (8B)",  # ✅ Ajouté
                    "provider": "huggingface",
                    "model_id": "meta-llama/Meta-Llama-3-8B-Instruct",
                    "parameters": {
                        "max_tokens": 8192,
                        "temperature": 0.7,
                        "top_p": 0.9
                    },
                    "requirements": {
                        "memory": "16GB RAM",
                        "cpu_cores": 8
                    },
                    "languages": ["FR", "EN", "ES", "DE", "IT"],
                    "use_cases": ["articles", "video_scripts", "documentation"]
                },
                "mistral-7b": {
                    "name": "Mistral 7B",  # ✅ Ajouté
                    "provider": "huggingface",
                    "model_id": "mistralai/Mistral-7B-Instruct-v0.2",
                    "parameters": {
                        "max_tokens": 8192,
                        "temperature": 0.7,
                        "top_p": 0.9
                    },
                    "requirements": {
                        "memory": "12GB RAM",
                        "cpu_cores": 6
                    },
                    "languages": ["FR", "EN", "ES", "DE", "IT"],
                    "use_cases": ["balanced", "general_purpose"]
                }
            },
            "fallbacks": {
                "phi-3-3.8b": [],
                "phi-3-14b": ["phi-3-3.8b"],
                "llama-3-8b": ["phi-3-3.8b"],
                "mistral-7b": ["phi-3-3.8b"]
            },
            "recommendations": {
                "quick_response": {
                    "model": "phi-3-3.8b",
                    "reason": "Fast and efficient for short text"
                },
                "high_quality": {
                    "model": "llama-3-8b",
                    "reason": "Best quality for complex content"
                },
                "balanced": {
                    "model": "mistral-7b",
                    "reason": "Good balance of speed and quality"
                }
            }
        }

    def get_model_info(self, model: str) -> dict:
        """Get information about a specific model"""
        info = self.config.get("models", {}).get(model, {})
        # Ensure 'name' field exists for tests
        if 'name' not in info and model in self.config.get("models", {}):
            info['name'] = model
        return info

    def get_fallback_models(self, model: str) -> list:
        """Get fallback chain for a model"""
        return self.config.get("fallbacks", {}).get(model, [])

    def get_all_models(self) -> dict:
        """Get all available models"""
        return self.config.get("models", {})

# Global settings instance
settings = Settings()