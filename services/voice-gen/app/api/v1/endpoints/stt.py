from fastapi import APIRouter, UploadFile, File, HTTPException
import whisper
import uuid
import os
from pathlib import Path
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Chargement Whisper
whisper_model = whisper.load_model(settings.WHISPER_MODEL)
logger.info("✅ Whisper chargé")

def convert_to_wav(input_bytes: bytes) -> str:
    from pydub import AudioSegment
    temp_input = settings.UPLOAD_DIR / f"temp_{uuid.uuid4()}.webm"
    with open(temp_input, "wb") as f:
        f.write(input_bytes)
    
    wav_path = temp_input.with_suffix('.wav')
    try:
        audio = AudioSegment.from_file(temp_input)
        audio = audio.set_channels(1).set_frame_rate(16000)
        audio.export(str(wav_path), format="wav")
    except:
        import shutil
        shutil.copy(temp_input, wav_path)
    
    temp_input.unlink()
    return str(wav_path)

@router.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    try:
        content = await file.read()
        input_path = convert_to_wav(content)
        result = whisper_model.transcribe(input_path, fp16=False)
        os.remove(input_path)
        return {"transcript": result["text"], "language": result.get("language", "unknown")}
    except Exception as e:
        logger.error(f"Erreur STT: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/transcribe-record")
async def transcribe_record(file: UploadFile = File(...)):
    try:
        filepath = settings.UPLOAD_DIR / f"recording_{uuid.uuid4()}.webm"
        content = await file.read()
        with open(filepath, "wb") as f:
            f.write(content)
        result = whisper_model.transcribe(str(filepath), fp16=False)
        filepath.unlink()
        return {"transcript": result["text"], "language": result.get("language", "unknown")}
    except Exception as e:
        logger.error(f"Erreur STT record: {e}")
        raise HTTPException(status_code=500, detail=str(e))