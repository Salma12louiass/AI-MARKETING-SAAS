import whisper
from pathlib import Path
from app.core.config import settings
from app.providers.base import BaseProvider
import logging

logger = logging.getLogger(__name__)

class WhisperProvider(BaseProvider):
    """Provider pour la transcription audio Whisper"""
    
    def __init__(self):
        self._model = None
        self._loaded = False
    
    def load(self) -> bool:
        try:
            self._model = whisper.load_model(settings.WHISPER_MODEL)
            self._loaded = True
            logger.info("✅ Whisper chargé avec succès")
            return True
        except Exception as e:
            logger.error(f"❌ Erreur chargement Whisper: {e}")
            return False
    
    def is_loaded(self) -> bool:
        return self._loaded and self._model is not None
    
    def unload(self) -> None:
        self._model = None
        self._loaded = False
    
    def transcribe(self, audio_path: str) -> dict:
        if not self.is_loaded():
            raise Exception("Whisper non chargé")
        
        result = self._model.transcribe(audio_path, fp16=False)
        return {
            "transcript": result["text"],
            "language": result.get("language", "unknown")
        }