"""
Service de cache Redis pour les images générées
"""

import json
import hashlib
from typing import Optional, Dict, Any
import redis

from ..core.logging import get_logger

logger = get_logger(__name__)


class CacheService:
    """Service de cache Redis"""

    def __init__(self, redis_url: str = "redis://localhost:6379/0"):
        """Initialise le cache Redis"""
        try:
            self.redis = redis.from_url(redis_url, decode_responses=True)
            self.redis.ping()
            self.enabled = True
            logger.info(f"✅ Redis cache enabled at {redis_url}")
        except Exception as e:
            logger.warning(f"⚠️ Redis not available: {e}. Cache disabled.")
            self.enabled = False
            self.redis = None

    def _generate_key(self, prompt: str, model: str, width: int, height: int, steps: int) -> str:
        """Génère une clé unique pour la requête"""
        data = f"{prompt}:{model}:{width}:{height}:{steps}"
        return f"img:{hashlib.md5(data.encode()).hexdigest()}"

    async def get(self, prompt: str, model: str, width: int, height: int, steps: int) -> Optional[Dict[str, Any]]:
        """Récupère une image du cache"""
        if not self.enabled:
            return None

        key = self._generate_key(prompt, model, width, height, steps)
        
        try:
            cached = self.redis.get(key)
            if cached:
                logger.info(f"📦 Cache HIT for: {prompt[:30]}...")
                return json.loads(cached)
            else:
                logger.info(f"🔍 Cache MISS for: {prompt[:30]}...")
                return None
        except Exception as e:
            logger.error(f"Redis get error: {e}")
            return None

    async def set(self, prompt: str, model: str, width: int, height: int, steps: int, 
                  image_base64: str, generation_time_ms: float, ttl: int = 86400):
        """Sauvegarde une image dans le cache"""
        if not self.enabled:
            return

        key = self._generate_key(prompt, model, width, height, steps)
        
        data = {
            "image_base64": image_base64,
            "generation_time_ms": generation_time_ms,
            "prompt": prompt,
            "model": model,
            "width": width,
            "height": height,
            "steps": steps
        }
        
        try:
            self.redis.setex(key, ttl, json.dumps(data))
            logger.info(f"💾 Cached image for: {prompt[:30]}... (TTL: {ttl}s)")
        except Exception as e:
            logger.error(f"Redis set error: {e}")

    async def clear(self, pattern: str = None):
        """Vide le cache"""
        if not self.enabled:
            return
        
        try:
            if pattern:
                keys = self.redis.keys(f"img:{pattern}*")
            else:
                keys = self.redis.keys("img:*")
            
            if keys:
                self.redis.delete(*keys)
                logger.info(f"🗑️ Cleared {len(keys)} cache entries")
        except Exception as e:
            logger.error(f"Redis clear error: {e}")