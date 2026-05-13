# app/core/config.py
import os
from pathlib import Path

class Settings:
    # API
    API_VERSION: str = "v1"
    API_PREFIX: str = f"/api/{API_VERSION}"
    
    # CORS
    ALLOWED_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8000",
        "http://localhost:8502"
    ]
    
    # Dossiers
    BASE_DIR: Path = Path(__file__).parent.parent.parent
    OUTPUT_DIR: Path = BASE_DIR / "outputs"
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    VOICE_CLONES_DIR: Path = BASE_DIR / "voice_clones"
    MODELS_DIR: Path = BASE_DIR / "models"
    TTS_CACHE_DIR: Path = BASE_DIR / "tts_cache"
    
    # Modèles
    WHISPER_MODEL: str = "tiny"
    XTTS_MODEL: str = "tts_models/multilingual/multi-dataset/xtts_v2"
    DEEPFILTERNET_MODEL_DIR: str = "models/DeepFilterNet3"
    
    # TTS par défaut
    DEFAULT_VOICE: str = "fr-FR-DeniseNeural"
    
    # Création des dossiers
    @classmethod
    def create_directories(cls):
        cls.OUTPUT_DIR.mkdir(exist_ok=True)
        cls.UPLOAD_DIR.mkdir(exist_ok=True)
        cls.VOICE_CLONES_DIR.mkdir(exist_ok=True)
        cls.MODELS_DIR.mkdir(exist_ok=True)
        cls.TTS_CACHE_DIR.mkdir(exist_ok=True)

settings = Settings()
settings.create_directories()