# app/api/v1/endpoints/speech_to_speech.py
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import Response
from pydub import AudioSegment
import uuid
import os
import shutil
from pathlib import Path
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# DeepFilterNet
DF_AVAILABLE = False
try:
    from df.enhance import enhance, init_df
    from df.io import load_audio, save_audio
    model, df_state, _ = init_df(model_base_dir=str(settings.MODELS_DIR / "DeepFilterNet3"))
    DF_AVAILABLE = True
    logger.info("✅ DeepFilterNet chargé")
except Exception as e:
    logger.warning(f"⚠️ DeepFilterNet non disponible: {e}")

def convert_to_wav(input_bytes: bytes) -> str:
    temp_input = settings.UPLOAD_DIR / f"temp_{uuid.uuid4()}.webm"
    with open(temp_input, "wb") as f:
        f.write(input_bytes)
    
    wav_path = temp_input.with_suffix('.wav')
    try:
        audio = AudioSegment.from_file(temp_input)
        audio = audio.set_channels(1).set_frame_rate(16000)
        audio.export(str(wav_path), format="wav")
    except:
        shutil.copy(temp_input, wav_path)
    
    temp_input.unlink()
    return str(wav_path)

@router.post("/clean")
async def clean_audio(file: UploadFile = File(...)):
    try:
        content = await file.read()
        input_path = convert_to_wav(content)
        output_path = settings.OUTPUT_DIR / f"cleaned_{uuid.uuid4()}.wav"
        
        if DF_AVAILABLE:
            try:
                audio_arr, sr = load_audio(input_path, sr=df_state.sr())
                enhanced = enhance(model, df_state, audio_arr)
                save_audio(str(output_path), enhanced, df_state.sr())
            except Exception as e:
                logger.warning(f"DeepFilterNet échoué: {e}")
                shutil.copy(input_path, output_path)
        else:
            shutil.copy(input_path, output_path)
        
        os.remove(input_path)
        
        with open(output_path, "rb") as f:
            audio_data = f.read()
        output_path.unlink()
        
        return Response(content=audio_data, media_type="audio/wav")
    except Exception as e:
        logger.error(f"Erreur nettoyage: {e}")
        raise HTTPException(status_code=500, detail=str(e))