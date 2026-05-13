from fastapi import HTTPException, status

class VoiceGenException(Exception):
    """Exception personnalisée pour voice-gen"""
    pass

class ModelNotLoadedException(VoiceGenException):
    def __init__(self, model_name: str):
        self.model_name = model_name
        super().__init__(f"Modèle {model_name} non chargé")

class AudioProcessingException(VoiceGenException):
    def __init__(self, message: str):
        super().__init__(f"Erreur traitement audio: {message}")

def raise_http_exception(status_code: int, detail: str):
    raise HTTPException(status_code=status_code, detail=detail)