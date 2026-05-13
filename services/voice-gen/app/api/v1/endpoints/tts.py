# app/api/v1/endpoints/tts.py
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import Response
import edge_tts
import uuid
import os
from pathlib import Path
from app.core.config import settings
from app.models.schemas import TTSRequest, VoiceCloneRequest
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Configuration TTS
os.environ['TTS_HOME'] = str(settings.TTS_CACHE_DIR)

# Chargement XTTS
XTTS_AVAILABLE = False
try:
    from TTS.api import TTS
    xtts_model = TTS(settings.XTTS_MODEL, gpu=False)
    XTTS_AVAILABLE = True
    logger.info("✅ XTTS-v2 chargé")
except Exception as e:
    logger.warning(f"⚠️ XTTS-v2 non disponible: {e}")

VOICES = {
    "Français": [
        {"id": "fr-FR-DeniseNeural", "name": "Denise", "gender": "female"},
        {"id": "fr-FR-HenriNeural", "name": "Henri", "gender": "male"},
    ],
    "English": [
        {"id": "en-US-JennyNeural", "name": "Jenny", "gender": "female"},
        {"id": "en-US-GuyNeural", "name": "Guy", "gender": "male"},
    ],
    "Arabic": [
        {"id": "ar-EG-SalmaNeural", "name": "Salma", "gender": "female"},
        {"id": "ar-EG-ShakirNeural", "name": "Shakir", "gender": "male"},
    ],
}

@router.get("/voices")
async def get_voices():
    return VOICES

@router.post("/generate")
async def generate_speech(request: TTSRequest):
    try:
        if request.voice_type == "custom" and request.custom_voice_id and XTTS_AVAILABLE:
            voice_file = None
            for ext in ['.wav', '.mp3', '.m4a', '.ogg']:
                path = settings.VOICE_CLONES_DIR / f"{request.custom_voice_id}{ext}"
                if path.exists():
                    voice_file = path
                    break
            
            if not voice_file:
                raise HTTPException(status_code=404, detail="Voix non trouvée")
            
            lang = "fr"
            for lang_name, voices in VOICES.items():
                for v in voices:
                    if v["id"] == request.voice:
                        if lang_name == "English":
                            lang = "en"
                        elif lang_name == "Arabic":
                            lang = "ar"
                        break
            
            filename = f"{uuid.uuid4()}.wav"
            filepath = settings.OUTPUT_DIR / filename
            
            xtts_model.tts_to_file(
                text=request.text,
                speaker_wav=str(voice_file),
                language=lang,
                file_path=str(filepath)
            )
            
            with open(filepath, "rb") as f:
                audio_data = f.read()
            filepath.unlink()
            
            return Response(content=audio_data, media_type="audio/wav")
        
        else:
            filename = f"{uuid.uuid4()}.mp3"
            filepath = settings.OUTPUT_DIR / filename
            
            communicate = edge_tts.Communicate(request.text, request.voice)
            await communicate.save(str(filepath))
            
            with open(filepath, "rb") as f:
                audio_data = f.read()
            filepath.unlink()
            
            return Response(content=audio_data, media_type="audio/mpeg")
            
    except Exception as e:
        logger.error(f"Erreur TTS: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/clone/upload")
async def upload_voice(file: UploadFile = File(...)):
    voice_id = str(uuid.uuid4())
    ext = os.path.splitext(file.filename)[1].lower()
    voice_path = settings.VOICE_CLONES_DIR / f"{voice_id}{ext}"
    content = await file.read()
    with open(voice_path, "wb") as f:
        f.write(content)
    return {"success": True, "voice_id": voice_id}

@router.get("/clone/list")
async def list_cloned_voices():
    voices = []
    for f in settings.VOICE_CLONES_DIR.iterdir():
        if f.suffix.lower() in ['.wav', '.mp3', '.m4a', '.ogg']:
            voices.append({"id": f.stem, "name": f"Ma voix ({f.stem[:6]}...)"})
    return voices

@router.post("/clone/generate")
async def clone_generate(request: VoiceCloneRequest):
    if not XTTS_AVAILABLE:
        raise HTTPException(status_code=500, detail="XTTS-v2 non disponible")
    
    voice_file = None
    for ext in ['.wav', '.mp3', '.m4a', '.ogg']:
        path = settings.VOICE_CLONES_DIR / f"{request.voice_id}{ext}"
        if path.exists():
            voice_file = path
            break
    
    if not voice_file:
        raise HTTPException(status_code=404, detail="Voix non trouvée")
    
    filename = f"{uuid.uuid4()}.wav"
    filepath = settings.OUTPUT_DIR / filename
    
    xtts_model.tts_to_file(
        text=request.text,
        speaker_wav=str(voice_file),
        language="fr",
        file_path=str(filepath)
    )
    
    with open(filepath, "rb") as f:
        audio_data = f.read()
    filepath.unlink()
    
    return Response(content=audio_data, media_type="audio/wav")