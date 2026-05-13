import os
from pathlib import Path
from app.core.config import settings
from app.providers.base import BaseProvider
from app.core.exceptions import ModelNotLoadedException
import logging

logger = logging.getLogger(__name__)

class XTTSProvider(BaseProvider):
    """Provider pour le clonage vocal XTTS-v2"""
    
    def __init__(self):
        self._model = None
        self._loaded = False
        os.environ['TTS_HOME'] = str(settings.TTS_CACHE_DIR)
    
    def load(self) -> bool:
        try:
            from TTS.api import TTS
            self._model = TTS(settings.XTTS_MODEL, gpu=False)
            self._loaded = True
            logger.info("✅ XTTS-v2 chargé avec succès")
            return True
        except Exception as e:
            logger.error(f"❌ Erreur chargement XTTS: {e}")
            self._loaded = False
            return False
    
    def is_loaded(self) -> bool:
        return self._loaded and self._model is not None
    
    def unload(self) -> None:
        self._model = None
        self._loaded = False
    
    def generate(self, text: str, speaker_wav: str, language: str = "fr") -> bytes:
        if not self.is_loaded():
            raise ModelNotLoadedException("XTTS-v2")
        
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            self._model.tts_to_file(
                text=text,
                speaker_wav=speaker_wav,
                language=language,
                file_path=tmp.name
            )
            with open(tmp.name, "rb") as f:
                audio_data = f.read()
            os.unlink(tmp.name)
            return audio_data
    
    def get_model(self):
        return self._model