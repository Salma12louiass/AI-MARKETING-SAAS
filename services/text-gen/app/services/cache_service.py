"""
Cache Service
Redis-based caching layer for generation results
"""

import logging
import json
from typing import Optional, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class CacheService:
    """
    Redis-based caching service for generation results
    
    Features:
    - Async Redis operations
    - TTL (Time To Live) support
    - Pattern-based deletion
    - Graceful degradation (if Redis unavailable)
    - JSON serialization for complex objects
    """

    def __init__(self, redis_url: str = "redis://localhost:6379/0"):
        """
        Initialize CacheService
        
        Args:
            redis_url: Redis connection URL (format: redis://host:port/db)
        """
        self.redis_url = redis_url
        self.redis_client = None
        self.connected = False
        logger.info(f"CacheService initialized with URL: {redis_url}")

    async def initialize(self) -> bool:
        """
        Connect to Redis
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            import redis.asyncio as redis_async
            
            self.redis_client = await redis_async.from_url(
                self.redis_url,
                encoding="utf-8",
                decode_responses=True
            )
            
            # Test connection
            await self.redis_client.ping()
            self.connected = True
            logger.info("✓ Redis connected successfully")
            return True
            
        except ImportError:
            logger.warning("redis package not installed. Cache disabled.")
            self.connected = False
            return False
            
        except Exception as e:
            logger.warning(f"Failed to connect to Redis: {e}. Cache disabled.")
            self.connected = False
            return False

    async def get(self, key: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value (dict) or None if not found or Redis unavailable
        """
        if not self.connected or self.redis_client is None:
            return None
            
        try:
            cached = await self.redis_client.get(key)
            if cached:
                logger.debug(f"Cache HIT: {key}")
                return json.loads(cached)
            else:
                logger.debug(f"Cache MISS: {key}")
                return None
                
        except Exception as e:
            logger.error(f"Cache GET error for key '{key}': {e}")
            return None

    async def set(
        self,
        key: str,
        value: Dict[str, Any],
        ttl: int = 3600
    ) -> bool:
        """
        Store a value in cache with TTL
        
        Args:
            key: Cache key
            value: Value to cache (dict)
            ttl: Time to live in seconds (default: 1 hour)
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.connected or self.redis_client is None:
            logger.debug(f"Cache disabled, skipping SET: {key}")
            return False
            
        try:
            await self.redis_client.setex(
                key,
                ttl,
                json.dumps(value)
            )
            logger.debug(f"Cache SET: {key} (TTL: {ttl}s)")
            return True
            
        except Exception as e:
            logger.error(f"Cache SET error for key '{key}': {e}")
            return False

    async def delete(self, key: str) -> bool:
        """
        Delete a key from cache
        
        Args:
            key: Cache key to delete
            
        Returns:
            bool: True if deleted, False if not found or error
        """
        if not self.connected or self.redis_client is None:
            return False
            
        try:
            result = await self.redis_client.delete(key)
            logger.debug(f"Cache DELETE: {key} (deleted: {result > 0})")
            return result > 0
            
        except Exception as e:
            logger.error(f"Cache DELETE error for key '{key}': {e}")
            return False

    async def clear_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching a pattern
        
        Args:
            pattern: Pattern to match (e.g., "gen:*" deletes all generation cache)
            
        Returns:
            int: Number of keys deleted
        """
        if not self.connected or self.redis_client is None:
            return 0
            
        try:
            keys = await self.redis_client.keys(pattern)
            if not keys:
                logger.debug(f"No keys matching pattern: {pattern}")
                return 0
                
            deleted = await self.redis_client.delete(*keys)
            logger.info(f"Cache CLEAR_PATTERN: {pattern} ({deleted} keys deleted)")
            return deleted
            
        except Exception as e:
            logger.error(f"Cache CLEAR_PATTERN error for pattern '{pattern}': {e}")
            return 0

    async def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics
        
        Returns:
            Dict with cache info (connected, db_size, etc.)
        """
        if not self.connected or self.redis_client is None:
            return {
                "connected": False,
                "message": "Redis not connected"
            }
            
        try:
            info = await self.redis_client.info()
            return {
                "connected": True,
                "used_memory": info.get("used_memory_human", "N/A"),
                "total_system_memory": info.get("total_system_memory_human", "N/A"),
                "evicted_keys": info.get("evicted_keys", 0),
                "expired_keys": info.get("expired_keys", 0),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Cache STATS error: {e}")
            return {
                "connected": False,
                "error": str(e)
            }

    async def close(self) -> None:
        """Close Redis connection"""
        if self.redis_client:
            try:
                await self.redis_client.close()
                self.connected = False
                logger.info("Redis connection closed")
            except Exception as e:
                logger.error(f"Error closing Redis connection: {e}")
