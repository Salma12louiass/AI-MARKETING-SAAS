from pydantic import BaseModel
from typing import Optional, List

class TTSRequest(BaseModel):
    text: str
    voice: str = "fr-FR-DeniseNeural"
    voice_type: str = "default"
    custom_voice_id: Optional[str] = None

class VoiceCloneRequest(BaseModel):
    text: str
    voice_id: str

class TranscribeResponse(BaseModel):
    transcript: str
    language: str = "unknown"

class HealthResponse(BaseModel):
    status: str
    whisper: bool
    xtts: bool
    deepfilternet: bool