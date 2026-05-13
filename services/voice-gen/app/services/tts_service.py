import edge_tts
import uuid
from pathlib import Path
from app.core.config import settings
from app.providers.xtts_provider import XTTSProvider
import logging

logger = logging.getLogger(__name__)

class TTSService:
    def __init__(self):
        self.xtts_provider = XTTSProvider()
        self.xtts_provider.load()
    
    async def generate_default(self, text: str, voice: str) -> bytes:
        """Génère un audio avec Edge-TTS"""
        output_path = settings.OUTPUT_DIR / f"{uuid.uuid4()}.mp3"
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(str(output_path))
        
        with open(output_path, "rb") as f:
            audio_data = f.read()
        output_path.unlink()
        
        return audio_data
    
    async def generate_cloned(self, text: str, voice_id: str) -> bytes:
        """Génère un audio avec voix clonée"""
        voice_file = settings.VOICE_CLONES_DIR / f"{voice_id}.wav"
        if not voice_file.exists():
            # Chercher avec extension
            for ext in ['.wav', '.mp3', '.m4a', '.ogg']:
                alt_path = settings.VOICE_CLONES_DIR / f"{voice_id}{ext}"
                if alt_path.exists():
                    voice_file = alt_path
                    break
        
        if not voice_file.exists():
            raise FileNotFoundError(f"Voix {voice_id} non trouvée")
        
        audio_data = self.xtts_provider.generate(text, str(voice_file))
        return audio_data