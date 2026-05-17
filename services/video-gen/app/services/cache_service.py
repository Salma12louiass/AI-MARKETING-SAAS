# app/services/cache_service.py (À CRÉER)

import redis
import hashlib
import json
from app.core.config import settings

class VideoCacheService:
    def __init__(self):
        self.redis_client = redis.from_url(settings.REDIS_URL)
        self.ttl = settings.CACHE_TTL
    
    def _generate_key(self, prompt: str, model: str, duration: int, 
                      aspect_ratio: str, fps: int) -> str:
        """Génère une clé unique basée sur tous les paramètres"""
        content = f"{prompt}|{model}|{duration}|{aspect_ratio}|{fps}"
        return f"video:{hashlib.md5(content.encode()).hexdigest()}"
    
    async def get(self, prompt: str, model: str, **params) -> Optional[str]:
        """Récupère une vidéo du cache"""
        key = self._generate_key(prompt, model, **params)
        cached = self.redis_client.get(key)
        if cached:
            return json.loads(cached)['video_path']
        return None
    
    async def set(self, prompt: str, model: str, video_path: str, **params):
        """Stocke une vidéo dans le cache"""
        key = self._generate_key(prompt, model, **params)
        self.redis_client.setex(
            key, 
            self.ttl, 
            json.dumps({'video_path': video_path})
        )