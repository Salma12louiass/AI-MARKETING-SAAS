# app/api/v1/endpoints/speech_to_speech.py
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import Response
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
df_state = None
model = None

try:
    from df.enhance import enhance, init_df
    from df.io import load_audio, save_audio
    
    # Vérifier si le modèle existe
    model_dir = settings.MODELS_DIR / "DeepFilterNet3"
    if model_dir.exists():
        model, df_state, _ = init_df(model_base_dir=str(model_dir))
        DF_AVAILABLE = True
        logger.info("✅ DeepFilterNet chargé avec succès")
    else:
        logger.warning(f"⚠️ DeepFilterNet modèle non trouvé dans {model_dir}")
except ImportError as e:
    logger.warning(f"⚠️ DeepFilterNet non installé: {e}")
except Exception as e:
    logger.warning(f"⚠️ Erreur chargement DeepFilterNet: {e}")


def convert_to_wav(file_bytes: bytes, original_filename: str) -> str:
    """
    Convertir un fichier audio en WAV 16kHz mono
    """
    temp_input = settings.UPLOAD_DIR / f"temp_input_{uuid.uuid4()}_{original_filename}"
    
    # Sauvegarder le fichier original
    with open(temp_input, "wb") as f:
        f.write(file_bytes)
    
    wav_path = temp_input.with_suffix('.wav')
    
    try:
        # Utiliser pydub pour la conversion
        from pydub import AudioSegment
        
        # Charger l'audio
        audio = AudioSegment.from_file(temp_input)
        
        # Convertir en mono, 16kHz
        audio = audio.set_channels(1).set_frame_rate(16000)
        
        # Exporter en WAV
        audio.export(str(wav_path), format="wav")
        
        logger.info(f"Audio converti en WAV: {wav_path}")
        
    except ImportError:
        logger.warning("pydub non disponible, copie directe")
        shutil.copy(temp_input, wav_path)
    except Exception as e:
        logger.warning(f"Erreur conversion audio: {e}")
        shutil.copy(temp_input, wav_path)
    
    # Nettoyer le fichier temporaire
    if temp_input.exists():
        temp_input.unlink()
    
    return str(wav_path)


@router.post("/clean")
async def clean_audio(file: UploadFile = File(...)):
    """
    Nettoyer un fichier audio (réduction de bruit)
    """
    try:
        logger.info(f"=== CLEAN AUDIO START ===")
        logger.info(f"File name: {file.filename}")
        logger.info(f"File content type: {file.content_type}")
        
        # Lire le fichier
        content = await file.read()
        logger.info(f"File size: {len(content)} bytes")
        
        # Convertir en WAV
        input_path = convert_to_wav(content, file.filename)
        logger.info(f"Input WAV path: {input_path}")
        
        # Générer le chemin de sortie
        output_filename = f"cleaned_{uuid.uuid4()}.wav"
        output_path = settings.OUTPUT_DIR / output_filename
        
        # Créer le dossier de sortie s'il n'existe pas
        settings.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        
        # Appliquer le nettoyage
        if DF_AVAILABLE and df_state is not None:
            try:
                logger.info("Utilisation de DeepFilterNet pour le nettoyage")
                
                # Charger l'audio
                audio_arr, sr = load_audio(input_path, sr=df_state.sr())
                logger.info(f"Audio chargé: {len(audio_arr)} samples, {sr} Hz")
                
                # Améliorer l'audio
                enhanced = enhance(model, df_state, audio_arr)
                logger.info(f"Audio amélioré: {len(enhanced)} samples")
                
                # Sauvegarder le résultat
                save_audio(str(output_path), enhanced, df_state.sr())
                logger.info(f"Audio nettoyé sauvegardé: {output_path}")
                
            except Exception as e:
                logger.error(f"Erreur DeepFilterNet: {e}")
                # Fallback: copie simple
                shutil.copy(input_path, output_path)
                logger.info(f"Fallback: copie simple vers {output_path}")
        else:
            logger.info("DeepFilterNet non disponible, copie simple")
            shutil.copy(input_path, output_path)
        
        # Nettoyer le fichier d'entrée
        if os.path.exists(input_path):
            os.remove(input_path)
            logger.info(f"Fichier d'entrée supprimé: {input_path}")
        
        # Lire le fichier de sortie
        with open(output_path, "rb") as f:
            audio_data = f.read()
        logger.info(f"Audio nettoyé taille: {len(audio_data)} bytes")
        
        # Nettoyer le fichier de sortie
        if output_path.exists():
            output_path.unlink()
            logger.info(f"Fichier de sortie temporaire supprimé: {output_path}")
        
        logger.info("=== CLEAN AUDIO SUCCESS ===")
        
        return Response(
            content=audio_data, 
            media_type="audio/wav",
            headers={
                "Content-Disposition": f"attachment; filename=cleaned_{uuid.uuid4()}.wav"
            }
        )
        
    except Exception as e:
        logger.error(f"Erreur nettoyage audio: {str(e)}")
        logger.exception(e)
        raise HTTPException(status_code=500, detail=f"Erreur lors du nettoyage: {str(e)}")


@router.post("/enhance")
async def enhance_audio(file: UploadFile = File(...)):
    """
    Améliorer la qualité audio (wrapper pour compatibilité)
    """
    return await clean_audio(file)


@router.get("/health")
async def health_check():
    """Vérifier l'état du service de nettoyage audio"""
    return {
        "status": "ok",
        "deepfilternet_available": DF_AVAILABLE,
        "output_dir": str(settings.OUTPUT_DIR),
        "upload_dir": str(settings.UPLOAD_DIR)
    }