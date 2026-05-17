from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints import tts, stt, speech_to_speech
from app.core.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="VoiceGen Service",
    description="Service de génération et traitement vocal IA",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tts.router, prefix="/api/v1", tags=["Text-to-Speech"])
app.include_router(stt.router, prefix="/api/v1", tags=["Speech-to-Text"])
app.include_router(speech_to_speech.router, prefix="/api/v1", tags=["Speech-to-Speech"])


@app.get("/")
async def root():
    return {
        "service": "voice-gen",
        "status": "running"
    }


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "voice-gen"
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8002,
        reload=True
    )

