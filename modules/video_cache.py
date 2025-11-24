"""
Video cache manager for VISTA Face Recognition
Prevents re-processing of already analyzed videos
"""

import os
import json
import hashlib
from datetime import datetime
from typing import Optional, Dict


class VideoCache:
    """Manages cache of processed videos"""
    
    def __init__(self, cache_file: str):
        """
        Initialize VideoCache
        
        Args:
            cache_file: Path to cache JSON file
        """
        self.cache_file = cache_file
        self._ensure_cache_exists()
    
    def _ensure_cache_exists(self):
        """Create cache file if it doesn't exist"""
        if not os.path.exists(self.cache_file):
            os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
            self._write_cache({})
    
    def _read_cache(self) -> Dict:
        """Read cache file"""
        try:
            with open(self.cache_file, 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def _write_cache(self, data: Dict):
        """Write cache file"""
        with open(self.cache_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def _get_video_hash(self, url: str) -> str:
        """Generate unique hash for video URL"""
        return hashlib.md5(url.encode()).hexdigest()
    
    def is_cached(self, url: str) -> bool:
        """
        Check if video is already processed
        
        Args:
            url: YouTube video URL
            
        Returns:
            True if cached, False otherwise
        """
        cache = self._read_cache()
        video_hash = self._get_video_hash(url)
        return video_hash in cache
    
    def get_cached_results(self, url: str) -> Optional[Dict]:
        """
        Get cached results for a video
        
        Args:
            url: YouTube video URL
            
        Returns:
            Cached results dict or None if not found
        """
        cache = self._read_cache()
        video_hash = self._get_video_hash(url)
        
        if video_hash in cache:
            return cache[video_hash]
        return None
    
    def save_results(self, url: str, results: list, stats: Dict):
        """
        Save processing results to cache
        
        Args:
            url: YouTube video URL
            results: List of frame results
            stats: Processing statistics
        """
        cache = self._read_cache()
        video_hash = self._get_video_hash(url)
        
        cache[video_hash] = {
            'url': url,
            'processed_at': datetime.now().isoformat(),
            'results': results,
            'stats': stats
        }
        
        self._write_cache(cache)
    
    def clear_cache(self, url: Optional[str] = None):
        """
        Clear cache for specific video or all videos
        
        Args:
            url: YouTube video URL (None to clear all)
        """
        if url is None:
            # Clear all cache
            self._write_cache({})
        else:
            # Clear specific video
            cache = self._read_cache()
            video_hash = self._get_video_hash(url)
            if video_hash in cache:
                del cache[video_hash]
                self._write_cache(cache)
    
    def get_cache_stats(self) -> Dict:
        """
        Get cache statistics
        
        Returns:
            Dictionary with cache stats
        """
        cache = self._read_cache()
        return {
            'total_videos': len(cache),
            'total_size_kb': os.path.getsize(self.cache_file) / 1024 if os.path.exists(self.cache_file) else 0
        }
