from pathlib import Path
import time

from .base import BaseVideoProvider, VideoGenerationResult
from app.services.video_orchestrator import VideoOrchestrator


class MarketingVideoProvider(BaseVideoProvider):
    """
    Provider marketing:
    - Génère image via image-gen
    - Génère voix via voice-gen
    - Anime image
    - Fusionne audio + vidéo
    """

    def __init__(self, image_api_url: str, voice_api_url: str):

        self.image_api_url = image_api_url
        self.voice_api_url = voice_api_url

        self.orchestrator = VideoOrchestrator(
            image_api_url=image_api_url,
            voice_api_url=voice_api_url
        )

    async def initialize(self):
        """
        Initialisation provider
        """
        return True

    async def health_check(self):
        """
        Vérification état provider
        """
        return True

    async def supports_model(self, model: str):
        """
        Vérifie si le modèle est supporté
        """
        return True

    async def get_model_info(self):
        """
        Retourne les infos du modèle
        """
        return {
            "name": "Marketing Video Provider",
            "type": "Image + Voice + Animation",
            "resolution": "1080x1920",
            "fps": 24
        }

    async def edit_video(self, *args, **kwargs):
        """
        Placeholder édition vidéo
        """
        return None

    async def generate(
        self,
        prompt: str,
        model: str = "marketing",
        duration: int = 15,
        fps: int = 24,
        aspect_ratio: str = "9:16",
        **kwargs
    ) -> VideoGenerationResult:

        start_time = time.time()

        # Génération vidéo orchestrée
        video_path = await self.orchestrator.generate_marketing_video(
            prompt=prompt,
            duration=duration,
            aspect_ratio=aspect_ratio
        )

        generation_time = int((time.time() - start_time) * 1000)

        video_file = Path(video_path)

        # Taille fichier
        if video_file.exists():
            size_mb = round(
                video_file.stat().st_size / (1024 * 1024),
                2
            )
        else:
            size_mb = 0

        return VideoGenerationResult(
            video_path=str(video_file),
            video_url=f"/videos/{video_file.name}",
            model="marketing-orchestrator",
            provider="marketing",
            duration_sec=float(duration),
            fps=fps,
            resolution="1080x1920",
            size_mb=size_mb,
            generation_time_ms=generation_time,
            cache_hit=False,
            metadata={
                "prompt": prompt,
                "aspect_ratio": aspect_ratio
            }
        )

