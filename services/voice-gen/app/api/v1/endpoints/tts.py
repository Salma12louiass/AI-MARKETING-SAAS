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
xtts_model = None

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
        {"id": "fr-FR-EloiseNeural", "name": "Eloise", "gender": "female"},
    ],
    "English": [
        {"id": "en-US-JennyNeural", "name": "Jenny", "gender": "female"},
        {"id": "en-US-GuyNeural", "name": "Guy", "gender": "male"},
        {"id": "en-GB-SoniaNeural", "name": "Sonia", "gender": "female"},
    ],
    "Arabic": [
        {"id": "ar-EG-SalmaNeural", "name": "Salma", "gender": "female"},
        {"id": "ar-EG-ShakirNeural", "name": "Shakir", "gender": "male"},
    ],
    "Spanish": [
        {"id": "es-ES-ElviraNeural", "name": "Elvira", "gender": "female"},
    ],
    "German": [
        {"id": "de-DE-KatjaNeural", "name": "Katja", "gender": "female"},
    ],
    "Italian": [
        {"id": "it-IT-ElsaNeural", "name": "Elsa", "gender": "female"},
    ],
}


@router.get("/voices")
async def get_voices():
    """Récupérer toutes les voix disponibles"""
    return VOICES


@router.post("/generate")
async def generate_speech(request: TTSRequest):
    """
    Générer un audio à partir d'un texte
    - voice_type: "default" (Edge-TTS) ou "cloned" (XTTS)
    - custom_voice_id: ID de la voix clonée (requis pour voice_type="cloned")
    """
    try:
        logger.info(f"TTS Request - Text: {request.text[:50]}... Voice: {request.voice}, Type: {request.voice_type}")
        
        # Cas voix clonée
        if request.voice_type == "cloned":
            if not XTTS_AVAILABLE:
                raise HTTPException(status_code=500, detail="XTTS-v2 non disponible")
            
            if not request.custom_voice_id:
                raise HTTPException(status_code=400, detail="custom_voice_id requis pour les voix clonées")
            
            # Chercher le fichier de la voix clonée
            voice_file = None
            for ext in ['.mp3', '.wav', '.ogg', '.m4a']:
                path = settings.VOICE_CLONES_DIR / f"{request.custom_voice_id}{ext}"
                if path.exists():
                    voice_file = path
                    break
            
            if not voice_file:
                logger.error(f"Fichier voix non trouvé pour ID: {request.custom_voice_id}")
                raise HTTPException(status_code=404, detail=f"Voix clonée non trouvée: {request.custom_voice_id}")
            
            logger.info(f"Fichier voix trouvé: {voice_file}")
            
            # Détecter la langue
            lang = "fr"
            for lang_name, voices in VOICES.items():
                for v in voices:
                    if v["id"] == request.voice:
                        if lang_name == "English":
                            lang = "en"
                        elif lang_name == "Arabic":
                            lang = "ar"
                        elif lang_name == "Spanish":
                            lang = "es"
                        elif lang_name == "German":
                            lang = "de"
                        elif lang_name == "Italian":
                            lang = "it"
                        break
            
            logger.info(f"Langue détectée: {lang}")
            
            # Générer avec XTTS
            filename = f"{uuid.uuid4()}.wav"
            filepath = settings.OUTPUT_DIR / filename
            
            try:
                xtts_model.tts_to_file(
                    text=request.text,
                    speaker_wav=str(voice_file),
                    language=lang,
                    file_path=str(filepath)
                )
                
                with open(filepath, "rb") as f:
                    audio_data = f.read()
                
                # Nettoyer
                if filepath.exists():
                    filepath.unlink()
                
                return Response(content=audio_data, media_type="audio/wav")
                
            except Exception as e:
                logger.error(f"Erreur XTTS: {e}")
                if filepath.exists():
                    filepath.unlink()
                raise HTTPException(status_code=500, detail=f"Erreur génération voix clonée: {str(e)}")
        
        # Cas voix standard (Edge-TTS)
        else:
            filename = f"{uuid.uuid4()}.mp3"
            filepath = settings.OUTPUT_DIR / filename
            
            try:
                communicate = edge_tts.Communicate(request.text, request.voice)
                await communicate.save(str(filepath))
                
                with open(filepath, "rb") as f:
                    audio_data = f.read()
                
                # Nettoyer
                if filepath.exists():
                    filepath.unlink()
                
                return Response(content=audio_data, media_type="audio/mpeg")
                
            except Exception as e:
                logger.error(f"Erreur Edge-TTS: {e}")
                if filepath.exists():
                    filepath.unlink()
                raise HTTPException(status_code=500, detail=f"Erreur génération voix standard: {str(e)}")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur TTS inattendue: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/clone/upload")
async def upload_voice(file: UploadFile = File(...)):
    """
    Uploader un fichier audio pour cloner une voix
    """
    try:
        voice_id = str(uuid.uuid4())
        
        # Extraire l'extension
        original_filename = file.filename or "audio.wav"
        ext = os.path.splitext(original_filename)[1].lower()
        if ext not in ['.mp3', '.wav', '.m4a', '.ogg']:
            ext = '.mp3'
        
        voice_path = settings.VOICE_CLONES_DIR / f"{voice_id}{ext}"
        
        # Lire et sauvegarder le fichier
        content = await file.read()
        with open(voice_path, "wb") as f:
            f.write(content)
        
        logger.info(f"Voix clonée sauvegardée: {voice_path}")
        
        return {"success": True, "voice_id": voice_id}
        
    except Exception as e:
        logger.error(f"Erreur upload voix: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/clone/list")
async def list_cloned_voices():
    """
    Lister toutes les voix clonées disponibles
    """
    voices = []
    try:
        for file_path in settings.VOICE_CLONES_DIR.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in ['.wav', '.mp3', '.m4a', '.ogg']:
                voices.append({
                    "id": file_path.stem,
                    "name": f"Voix clonée ({file_path.stem[:8]}...)",
                    "file": file_path.name,
                    "size": file_path.stat().st_size
                })
        
        logger.info(f"Voix clonées trouvées: {len(voices)}")
        return voices
        
    except Exception as e:
        logger.error(f"Erreur liste voix clonées: {e}")
        return []


@router.post("/clone/generate")
async def clone_generate(request: VoiceCloneRequest):
    """
    Générer un audio avec une voix clonée (alternative)
    """
    if not XTTS_AVAILABLE:
        raise HTTPException(status_code=500, detail="XTTS-v2 non disponible")
    
    try:
        # Chercher le fichier de la voix clonée
        voice_file = None
        for ext in ['.mp3', '.wav', '.m4a', '.ogg']:
            path = settings.VOICE_CLONES_DIR / f"{request.voice_id}{ext}"
            if path.exists():
                voice_file = path
                break
        
        if not voice_file:
            raise HTTPException(status_code=404, detail=f"Voix clonée non trouvée: {request.voice_id}")
        
        # Générer avec XTTS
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
        
        # Nettoyer
        if filepath.exists():
            filepath.unlink()
        
        return Response(content=audio_data, media_type="audio/wav")
        
    except Exception as e:
        logger.error(f"Erreur clone generate: {e}")
        if 'filepath' in locals() and filepath.exists():
            filepath.unlink()
        raise HTTPException(status_code=500, detail=str(e))


def get_cloned_voice_path(voice_id: str) -> Path:
    """Retourne le chemin du fichier de la voix clonée"""
    for ext in ['.mp3', '.wav', '.m4a', '.ogg']:
        voice_path = settings.VOICE_CLONES_DIR / f"{voice_id}{ext}"
        if voice_path.exists():
            return voice_path
    raise HTTPException(status_code=400, detail=f"Invalid voice '{voice_id}'.")