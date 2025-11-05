"""
Cache Manager - handles caching of search results
"""
import logging
import json
import hashlib
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import os
from pathlib import Path

logger = logging.getLogger(__name__)


class CacheManager:
    """Manages caching of search results"""
    
    def __init__(self, config: Dict[str, Any]):
        self.enabled = config.get('enabled', True)
        self.ttl = config.get('ttl', 3600)  # Time to live in seconds
        self.cache_path = Path(config.get('path', 'data/cache'))
        
        # Stats
        self.hits = 0
        self.misses = 0
        
        if self.enabled:
            self._ensure_cache_dir()
    
    def _ensure_cache_dir(self):
        """Ensure cache directory exists"""
        self.cache_path.mkdir(parents=True, exist_ok=True)
    
    def _get_cache_file(self, key: str) -> Path:
        """Get cache file path for key"""
        # Use first 2 chars as subdirectory for better organization
        subdir = self.cache_path / key[:2]
        subdir.mkdir(exist_ok=True)
        return subdir / f"{key}.json"
    
    async def get(self, key: str) -> Optional[Dict[str, Any]]:
        """
        Get cached value
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        if not self.enabled:
            return None
        
        cache_file = self._get_cache_file(key)
        
        if not cache_file.exists():
            self.misses += 1
            return None
        
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                cached = json.load(f)
            
            # Check if expired
            cached_at = datetime.fromisoformat(cached['cached_at'])
            if datetime.now() - cached_at > timedelta(seconds=self.ttl):
                logger.debug(f"Cache expired for key: {key}")
                cache_file.unlink()  # Delete expired cache
                self.misses += 1
                return None
            
            self.hits += 1
            logger.debug(f"Cache hit for key: {key}")
            return cached['data']
            
        except Exception as e:
            logger.error(f"Cache read error: {e}")
            self.misses += 1
            return None
    
    async def set(self, key: str, value: Dict[str, Any]):
        """
        Set cache value
        
        Args:
            key: Cache key
            value: Value to cache
        """
        if not self.enabled:
            return
        
        cache_file = self._get_cache_file(key)
        
        try:
            cached = {
                'cached_at': datetime.now().isoformat(),
                'key': key,
                'data': value
            }
            
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cached, f, ensure_ascii=False, indent=2)
            
            logger.debug(f"Cached key: {key}")
            
        except Exception as e:
            logger.error(f"Cache write error: {e}")
    
    async def delete(self, key: str):
        """
        Delete cached value
        
        Args:
            key: Cache key
        """
        if not self.enabled:
            return
        
        cache_file = self._get_cache_file(key)
        
        if cache_file.exists():
            cache_file.unlink()
            logger.debug(f"Deleted cache key: {key}")
    
    async def clear(self):
        """Clear all cache"""
        if not self.enabled:
            return
        
        import shutil
        
        if self.cache_path.exists():
            shutil.rmtree(self.cache_path)
            self._ensure_cache_dir()
            logger.info("Cache cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        
        # Count cache files
        cache_count = sum(1 for _ in self.cache_path.rglob('*.json'))
        
        # Calculate cache size
        cache_size = sum(f.stat().st_size for f in self.cache_path.rglob('*.json'))
        
        return {
            'enabled': self.enabled,
            'hits': self.hits,
            'misses': self.misses,
            'hit_rate': f"{hit_rate:.1f}%",
            'total_requests': total,
            'cached_items': cache_count,
            'cache_size_mb': round(cache_size / 1024 / 1024, 2),
            'ttl_seconds': self.ttl
        }