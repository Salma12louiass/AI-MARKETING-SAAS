"""
Video Generation Service
Service principal de génération de vidéo avec cache intelligent et support multilingue
"""

import logging
import hashlib
import json
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from pathlib import Path
from dataclasses import dataclass, asdict

from app.providers.base import BaseVideoProvider, VideoGenerationResult

logger = logging.getLogger(__name__)


@dataclass
class CacheEntry:
    """Entrée du cache vidéo"""
    video_path: str
    video_url: str
    model: str
    duration: float
    fps: int
    resolution: str
    size_mb: float
    created_at: str  # ISO format string
    access_count: int = 0


class VideoCacheService:
    """
    Service de cache intelligent pour les vidéos générées
    
    Stratégies:
    - Cache basé sur hash du prompt + paramètres
    - TTL configurable (24h par défaut)
    - LRU pour l'éviction
    - Support mémoire et Redis
    """
    
    def __init__(self, 
                 cache_ttl: int = 86400,  # 24 heures
                 max_size: int = 50,  # Max 50 vidéos en cache
                 use_redis: bool = False,
                 redis_url: str = "redis://localhost:6379/2"):
        
        self.cache_ttl = cache_ttl
        self.max_size = max_size
        self.use_redis = use_redis
        self._memory_cache: Dict[str, CacheEntry] = {}
        self._redis_client = None
        
        if use_redis:
            try:
                import redis
                self._redis_client = redis.from_url(redis_url)
                self._redis_client.ping()
                logger.info("Redis cache initialized successfully")
            except Exception as e:
                logger.warning(f"Redis unavailable, falling back to memory cache: {e}")
                self.use_redis = False
        
        logger.info(f"VideoCacheService initialized (TTL: {cache_ttl}s, Max: {max_size}, Redis: {use_redis})")
    
    def _generate_key(self, 
                      prompt: str, 
                      model: str, 
                      duration: int,
                      aspect_ratio: str,
                      fps: int,
                      style: str) -> str:
        """
        Génère une clé unique basée sur tous les paramètres
        Utilise un hash MD5 pour réduire la taille
        """
        # Normaliser le prompt (lowercase, strip)
        normalized_prompt = prompt.lower().strip()
        
        # Créer la chaîne canonique
        content = f"{normalized_prompt}|{model}|{duration}|{aspect_ratio}|{fps}|{style}"
        
        # Générer le hash
        hash_key = hashlib.md5(content.encode()).hexdigest()
        
        return f"video:{hash_key}"
    
    async def get(self, 
                  prompt: str, 
                  model: str, 
                  duration: int,
                  aspect_ratio: str,
                  fps: int,
                  style: str) -> Optional[CacheEntry]:
        """
        Récupère une vidéo du cache si disponible et non expirée
        """
        key = self._generate_key(prompt, model, duration, aspect_ratio, fps, style)
        
        try:
            if self.use_redis and self._redis_client:
                # Récupérer depuis Redis
                data = self._redis_client.get(key)
                if data:
                    entry_dict = json.loads(data)
                    entry = CacheEntry(**entry_dict)
                    
                    # Vérifier l'expiration
                    created_at = datetime.fromisoformat(entry_dict['created_at'])
                    if created_at > datetime.now() - timedelta(seconds=self.cache_ttl):
                        entry.access_count += 1
                        await self._update_access_count(key, entry.access_count)
                        logger.info(f"Cache HIT (Redis): {key[:20]}...")
                        return entry
                    else:
                        # Expiré, supprimer
                        self._redis_client.delete(key)
                        logger.info(f"Cache expired (Redis): {key[:20]}...")
                        return None
            else:
                # Cache mémoire
                if key in self._memory_cache:
                    entry = self._memory_cache[key]
                    
                    # Vérifier l'expiration
                    created_at = datetime.fromisoformat(entry.created_at)
                    if created_at > datetime.now() - timedelta(seconds=self.cache_ttl):
                        entry.access_count += 1
                        logger.info(f"Cache HIT (Memory): {key[:20]}...")
                        return entry
                    else:
                        # Expiré, supprimer
                        del self._memory_cache[key]
                        logger.info(f"Cache expired (Memory): {key[:20]}...")
                        return None
                        
        except Exception as e:
            logger.error(f"Cache get error: {e}")
        
        logger.info(f"Cache MISS: {prompt[:50]}...")
        return None
    
    async def set(self,
                  prompt: str,
                  model: str,
                  duration: int,
                  aspect_ratio: str,
                  fps: int,
                  style: str,
                  result: VideoGenerationResult) -> None:
        """
        Stocke une vidéo dans le cache
        """
        key = self._generate_key(prompt, model, duration, aspect_ratio, fps, style)
        
        entry = CacheEntry(
            video_path=result.video_path,
            video_url=result.video_url,
            model=result.model,
            duration=result.duration_sec,
            fps=result.fps,
            resolution=result.resolution,
            size_mb=result.size_mb,
            created_at=datetime.now().isoformat(),
            access_count=1
        )
        
        try:
            if self.use_redis and self._redis_client:
                # Stocker dans Redis avec TTL
                self._redis_client.setex(
                    key,
                    self.cache_ttl,
                    json.dumps(asdict(entry))
                )
                logger.info(f"Cached in Redis: {key[:20]}...")
            else:
                # Cache mémoire avec gestion de taille
                if len(self._memory_cache) >= self.max_size:
                    # Éviction LRU: supprimer l'entrée la moins accédée
                    oldest_key = min(self._memory_cache.keys(), 
                                   key=lambda k: self._memory_cache[k].access_count)
                    del self._memory_cache[oldest_key]
                    logger.info(f"Evicted from memory cache: {oldest_key[:20]}...")
                
                self._memory_cache[key] = entry
                logger.info(f"Cached in memory: {key[:20]}...")
                
        except Exception as e:
            logger.error(f"Cache set error: {e}")
    
    async def _update_access_count(self, key: str, count: int) -> None:
        """Met à jour le compteur d'accès pour le cache Redis"""
        if self.use_redis and self._redis_client:
            data = self._redis_client.get(key)
            if data:
                entry_dict = json.loads(data)
                entry_dict['access_count'] = count
                self._redis_client.setex(key, self.cache_ttl, json.dumps(entry_dict))
    
    async def clear(self) -> None:
        """Vide tout le cache"""
        if self.use_redis and self._redis_client:
            # Supprimer toutes les clés video:*
            keys = self._redis_client.keys("video:*")
            if keys:
                self._redis_client.delete(*keys)
                logger.info(f"Cleared {len(keys)} entries from Redis cache")
        else:
            cache_size = len(self._memory_cache)
            self._memory_cache.clear()
            logger.info(f"Cleared {cache_size} entries from memory cache")
    
    async def get_stats(self) -> Dict[str, Any]:
        """Retourne les statistiques du cache"""
        if self.use_redis and self._redis_client:
            keys = self._redis_client.keys("video:*")
            return {
                "type": "redis",
                "total_entries": len(keys),
                "max_size": "unlimited",
                "ttl_seconds": self.cache_ttl
            }
        else:
            return {
                "type": "memory",
                "total_entries": len(self._memory_cache),
                "max_size": self.max_size,
                "ttl_seconds": self.cache_ttl,
                "usage_percent": round(len(self._memory_cache) / self.max_size * 100, 2) if self.max_size > 0 else 0
            }


class LanguageDetector:
    """
    Détection de langue pour le service multilingue
    Supporte : FR, EN, ES, DE, IT, PT, NL
    """
    
    # Mapping des codes ISO vers noms
    LANGUAGE_NAMES = {
        'fr': 'French',
        'en': 'English',
        'es': 'Spanish',
        'de': 'German',
        'it': 'Italian',
        'pt': 'Portuguese',
        'nl': 'Dutch'
    }
    
    # Mapping pour amélioration du prompt
    PROMPT_IMPROVEMENTS = {
        'fr': "Génère une vidéo marketing de haute qualité montrant : ",
        'en': "Generate a high-quality marketing video showing: ",
        'es': "Genera un video marketing de alta calidad mostrando: ",
        'de': "Erstelle ein hochwertiges Marketingvideo das zeigt: ",
        'it': "Genera un video marketing di alta qualità che mostra: ",
        'pt': "Gere um vídeo de marketing de alta qualidade mostrando: ",
        'nl': "Genereer een hoogwaardige marketingvideo die toont: "
    }
    
    def __init__(self):
        self._detector = None
        self._try_initialize_detector()
    
    def _try_initialize_detector(self):
        """Tente d'initialiser le détecteur de langue"""
        try:
            from langdetect import detect, DetectorFactory
            DetectorFactory.seed = 0
            self._detector = detect
            logger.info("Language detector initialized (langdetect)")
        except ImportError:
            logger.warning("langdetect not installed, using fallback detection")
            self._detector = self._fallback_detect
    
    def _fallback_detect(self, text: str) -> str:
        """Détection basée sur les caractères spéciaux (fallback)"""
        text_lower = text.lower()
        # Français
        if any(c in 'éèêëàâäôöûüç' for c in text_lower):
            return 'fr'
        # Espagnol
        if any(c in 'áéíóúñ¿¡' for c in text_lower):
            return 'es'
        # Allemand
        if any(c in 'äöüß' for c in text_lower):
            return 'de'
        # Italien
        if any(c in 'àèéìòù' for c in text_lower):
            return 'it'
        # Portugais
        if any(c in 'ãõáéíóúç' for c in text_lower):
            return 'pt'
        # Néerlandais
        if any(c in 'ij' for c in text_lower):
            return 'nl'
        return 'en'
    
    def detect(self, text: str) -> str:
        """
        Détecte la langue du texte
        
        Args:
            text: Texte à analyser
            
        Returns:
            Code ISO de la langue (2 lettres)
        """
        if not text or len(text) < 5:
            return 'en'
        
        try:
            if self._detector:
                lang = self._detector(text)
                if lang in self.LANGUAGE_NAMES:
                    return lang
            return 'en'
        except Exception as e:
            logger.debug(f"Language detection failed: {e}, defaulting to English")
            return 'en'
    
    def improve_prompt(self, prompt: str, target_lang: str = 'en') -> str:
        """
        Améliore le prompt en ajoutant un préfixe selon la langue
        
        Args:
            prompt: Prompt original
            target_lang: Langue cible
            
        Returns:
            Prompt amélioré
        """
        prefix = self.PROMPT_IMPROVEMENTS.get(target_lang, self.PROMPT_IMPROVEMENTS['en'])
        
        # Capitaliser la première lettre du prompt
        if prompt:
            improved_prompt = prefix + prompt[0].upper() + prompt[1:] if len(prompt) > 1 else prefix + prompt
        else:
            improved_prompt = prefix
        
        # Ajouter des mots-clés marketing
        marketing_keywords = {
            'en': ["high quality", "cinematic", "professional", "engaging"],
            'fr': ["haute qualité", "cinématique", "professionnel", "engageant"],
            'es': ["alta calidad", "cinemático", "profesional", "atractivo"],
            'de': ["hohe Qualität", "kinematografisch", "professionell", "ansprechend"]
        }
        
        keywords = marketing_keywords.get(target_lang, marketing_keywords['en'])
        improved_prompt += " " + ", ".join(keywords[:2])
        
        return improved_prompt
    
    def get_supported_languages(self) -> List[str]:
        """Retourne la liste des langues supportées"""
        return list(self.LANGUAGE_NAMES.keys())


class VideoGenerationService:
    """
    Service principal de génération de vidéo
    
    Responsabilités :
    - Sélection du modèle selon le cas d'usage
    - Gestion du cache intelligent
    - Détection et support multilingue
    - Métriques et monitoring
    - Fallback automatique
    """
    
    # Modèles par défaut selon le cas d'usage
    MODEL_USE_CASES = {
        "social_media": "zeroscope-small",
        "youtube": "zeroscope-medium",
        "cinematic": "modelscope",
        "animation": "animatediff",
        "fast": "zeroscope-small",
        "high_quality": "zeroscope-medium"
    }
    
    def __init__(self, provider: BaseVideoProvider):
        """
        Initialise le service de génération vidéo
        
        Args:
            provider: Provider IA à utiliser (Strategy Pattern)
        """
        self.provider = provider
        self.cache = VideoCacheService(use_redis=False)  # Mettre True pour Redis
        self.lang_detector = LanguageDetector()
        
        # Métriques
        self.metrics = {
            "total_generations": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "average_generation_time_ms": 0,
            "total_generation_time_ms": 0,
            "errors": 0
        }
        
        logger.info("VideoGenerationService initialized")
        logger.info(f"Supported languages: {self.lang_detector.get_supported_languages()}")
    
    async def generate(
        self,
        prompt: str,
        model: str = "auto",
        duration: int = 4,
        fps: int = 8,
        aspect_ratio: str = "9:16",
        style: str = "realistic",
        negative_prompt: Optional[str] = None,
        language: str = "auto",
        seed: Optional[int] = None,
        num_videos: int = 1,
        use_cache: bool = True,
        improve_prompt: bool = True,
        **kwargs
    ) -> VideoGenerationResult:
        """
        Génère une vidéo avec logique intelligente
        
        Features :
        - Sélection automatique du modèle si model="auto"
        - Détection automatique de la langue
        - Cache basé sur la similarité
        - Fallback automatique en cas d'erreur
        
        Args:
            prompt: Description textuelle
            model: Modèle à utiliser ("auto" pour sélection automatique)
            duration: Durée en secondes
            fps: Images par seconde
            aspect_ratio: Format d'aspect
            style: Style visuel
            negative_prompt: Ce qu'il faut éviter
            language: Langue ("auto" pour détection)
            seed: Seed pour reproductibilité
            num_videos: Nombre de variations
            use_cache: Utiliser le cache
            improve_prompt: Améliorer le prompt automatiquement
            
        Returns:
            VideoGenerationResult avec la vidéo générée
        """
        
        start_time = datetime.now()
        self.metrics["total_generations"] += 1
        
        try:
            # 1. Détection et amélioration de la langue
            detected_lang = language
            if language == "auto":
                detected_lang = self.lang_detector.detect(prompt)
            
            logger.info(f"Language detection: {detected_lang} for prompt: {prompt[:50]}...")
            
            # 2. Amélioration du prompt
            final_prompt = prompt
            if improve_prompt:
                final_prompt = self.lang_detector.improve_prompt(prompt, detected_lang)
                if final_prompt != prompt:
                    logger.info(f"Prompt improved: {prompt[:50]}... -> {final_prompt[:50]}...")
            
            # 3. Sélection automatique du modèle
            final_model = model
            if model == "auto":
                final_model = self._auto_select_model(
                    prompt=final_prompt,
                    duration=duration,
                    style=style,
                    **kwargs
                )
                logger.info(f"Auto-selected model: {final_model}")
            
            # 4. Vérification du cache
            if use_cache:
                cached = await self.cache.get(
                    prompt=final_prompt,
                    model=final_model,
                    duration=duration,
                    aspect_ratio=aspect_ratio,
                    fps=fps,
                    style=style
                )
                
                if cached:
                    self.metrics["cache_hits"] += 1
                    logger.info(f"Cache HIT for model={final_model}")
                    
                    # Retourner résultat du cache
                    generation_time_ms = int((datetime.now() - start_time).total_seconds() * 1000)
                    
                    return VideoGenerationResult(
                        video_path=cached.video_path,
                        video_url=cached.video_url,
                        model=cached.model,
                        provider="cache",
                        duration_sec=cached.duration,
                        fps=cached.fps,
                        resolution=cached.resolution,
                        size_mb=cached.size_mb,
                        generation_time_ms=generation_time_ms,
                        cache_hit=True,
                        metadata={
                            "cached_at": cached.created_at,
                            "original_language": detected_lang,
                            "improved_prompt": final_prompt != prompt
                        }
                    )
            
            self.metrics["cache_misses"] += 1
            
            # 5. Génération réelle avec fallback
            try:
                result = await self.provider.generate(
                    prompt=final_prompt,
                    model=final_model,
                    duration=duration,
                    fps=fps,
                    aspect_ratio=aspect_ratio,
                    style=style,
                    negative_prompt=negative_prompt,
                    seed=seed,
                    **kwargs
                )
                
            except Exception as e:
                logger.error(f"Generation failed with {final_model}: {e}")
                
                # Fallback: essayer zeroscope-small si ce n'était pas déjà le cas
                if final_model != "zeroscope-small":
                    logger.info("Attempting fallback to zeroscope-small...")
                    result = await self.provider.generate(
                        prompt=final_prompt,
                        model="zeroscope-small",
                        duration=min(duration, 4),  # Small max 4s
                        fps=min(fps, 12),
                        aspect_ratio=aspect_ratio,
                        style=style,
                        negative_prompt=negative_prompt,
                        seed=seed,
                        **kwargs
                    )
                    # Ajouter metadata de fallback
                    if not hasattr(result, 'metadata') or result.metadata is None:
                        result.metadata = {}
                    result.metadata["fallback"] = f"{final_model} -> zeroscope-small"
                else:
                    raise
            
            # 6. Stocker dans le cache
            if use_cache and not result.cache_hit:
                await self.cache.set(
                    prompt=final_prompt,
                    model=final_model,
                    duration=duration,
                    aspect_ratio=aspect_ratio,
                    fps=fps,
                    style=style,
                    result=result
                )
            
            # 7. Mettre à jour les métriques
            generation_time = (datetime.now() - start_time).total_seconds() * 1000
            self.metrics["total_generation_time_ms"] += generation_time
            if self.metrics["total_generations"] > 0:
                self.metrics["average_generation_time_ms"] = (
                    self.metrics["total_generation_time_ms"] / self.metrics["total_generations"]
                )
            
            # 8. Ajouter des métadonnées
            if not hasattr(result, 'metadata') or result.metadata is None:
                result.metadata = {}
            result.metadata["language"] = detected_lang
            result.metadata["improved_prompt"] = final_prompt if final_prompt != prompt else None
            result.metadata["auto_selected_model"] = model == "auto"
            
            logger.info(f"Video generation completed: {result.video_path} in {generation_time:.0f}ms")
            
            return result
            
        except Exception as e:
            self.metrics["errors"] += 1
            logger.error(f"Video generation failed: {e}", exc_info=True)
            raise
    
    def _auto_select_model(self, prompt: str, duration: int, style: str, **kwargs) -> str:
        """
        Sélectionne automatiquement le modèle le plus adapté
        
        Critères:
        - Durée (plus long = besoin de zeroscope-medium)
        - Style (cinematic = modelscope)
        - Longueur du prompt
        """
        
        # Règle 1: Animation / Cartoon style
        if style in ["animated", "cartoon"]:
            if self.provider.supports_model("animatediff"):
                return "animatediff"
        
        # Règle 2: Durée longue (> 4s)
        if duration > 4:
            if self.provider.supports_model("zeroscope-medium"):
                return "zeroscope-medium"
        
        # Règle 3: Style cinématique
        if style == "cinematic":
            if self.provider.supports_model("modelscope"):
                return "modelscope"
        
        # Règle 4: Prompt long ou complexe
        if len(prompt) > 200:
            if self.provider.supports_model("zeroscope-medium"):
                return "zeroscope-medium"
        
        # Default: zeroscope-small (rapide et léger)
        return "zeroscope-small"
    
    async def get_available_models(self) -> Dict[str, Any]:
        """Retourne les modèles disponibles avec leurs informations"""
        
        available = await self.provider.get_available_models()
        models_info = {}
        
        for model in available:
            if self.provider.supports_model(model):
                info = await self.provider.get_model_info(model)
                if info:
                    models_info[model] = info
        
        return models_info
    
    async def health_check(self) -> bool:
        """Vérifie si le service est fonctionnel"""
        try:
            # Vérifier le provider
            provider_healthy = await self.provider.health_check()
            
            # Vérifier le cache
            cache_stats = await self.cache.get_stats()
            cache_healthy = cache_stats.get("total_entries", 0) >= 0
            
            return provider_healthy and cache_healthy
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False
    
    async def get_metrics(self) -> Dict[str, Any]:
        """Retourne les métriques du service"""
        cache_stats = await self.cache.get_stats()
        
        hit_rate = 0
        total_requests = self.metrics["cache_hits"] + self.metrics["cache_misses"]
        if total_requests > 0:
            hit_rate = (self.metrics["cache_hits"] / total_requests) * 100
        
        return {
            "total_generations": self.metrics["total_generations"],
            "cache_hits": self.metrics["cache_hits"],
            "cache_misses": self.metrics["cache_misses"],
            "cache_hit_rate": round(hit_rate, 2),
            "average_generation_time_ms": round(self.metrics["average_generation_time_ms"], 2),
            "errors": self.metrics["errors"],
            "cache_stats": cache_stats
        }
    
    async def clear_cache(self) -> None:
        """Vide le cache vidéo"""
        await self.cache.clear()
        logger.info("Video cache cleared")
    
    async def get_supported_languages(self) -> List[str]:
        """Retourne les langues supportées"""
        return self.lang_detector.get_supported_languages()