"""
Pexels Provider - implementation for Pexels API
"""
import logging
from typing import Dict, Any, List
import aiohttp
from core.base_provider import BaseProvider, MediaResult

logger = logging.getLogger(__name__)


class PexelsProvider(BaseProvider):
    """Pexels media provider for videos and images"""
    
    BASE_URL = "https://api.pexels.com"
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.supported_types = ['video', 'image']
    
    async def search(self, query: Dict[str, Any], max_results: int = 20) -> List[MediaResult]:
        """Search Pexels for videos and images"""
        if not await self.check_rate_limit():
            return []
        
        if not self.api_key:
            logger.warning("Pexels API key not configured")
            return []
        
        results = []
        content_types = query.get('content_types', ['video', 'image'])
        
        # Search videos if requested
        if 'video' in content_types:
            video_results = await self._search_videos(query, max_results // 2)
            results.extend(video_results)
        
        # Search images if requested
        if 'image' in content_types or 'photo' in content_types:
            image_results = await self._search_images(query, max_results // 2)
            results.extend(image_results)
        
        return results[:max_results]
    
    async def _search_videos(self, query: Dict[str, Any], max_results: int) -> List[MediaResult]:
        """Search for videos on Pexels"""
        search_query = self._build_search_query(query)
        
        url = f"{self.BASE_URL}/videos/search"
        params = {
            'query': search_query,
            'per_page': min(max_results, 80),
            'page': 1
        }
        
        headers = {
            'Authorization': self.api_key
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, headers=headers) as response:
                    if response.status != 200:
                        logger.error(f"Pexels API error: {response.status}")
                        return []
                    
                    data = await response.json()
                    return self._parse_video_results(data, query)
                    
        except Exception as e:
            logger.error(f"Pexels video search error: {e}")
            return []
    
    async def _search_images(self, query: Dict[str, Any], max_results: int) -> List[MediaResult]:
        """Search for images on Pexels"""
        search_query = self._build_search_query(query)
        
        url = f"{self.BASE_URL}/v1/search"
        params = {
            'query': search_query,
            'per_page': min(max_results, 80),
            'page': 1
        }
        
        headers = {
            'Authorization': self.api_key
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, headers=headers) as response:
                    if response.status != 200:
                        logger.error(f"Pexels API error: {response.status}")
                        return []
                    
                    data = await response.json()
                    return self._parse_image_results(data, query)
                    
        except Exception as e:
            logger.error(f"Pexels image search error: {e}")
            return []
    
    def _build_search_query(self, query: Dict[str, Any]) -> str:
        """Build search query string from structured query"""
        tags = self._extract_tags_from_query(query)
        # Pexels works best with natural phrases
        return ' '.join(tags[:5])
    
    def _parse_video_results(self, data: Dict[str, Any], query: Dict[str, Any]) -> List[MediaResult]:
        """Parse Pexels video API response"""
        results = []
        query_tags = self._extract_tags_from_query(query)
        
        for video in data.get('videos', []):
            # Get best quality video file
            video_files = video.get('video_files', [])
            if not video_files:
                continue
            
            # Prefer HD quality
            best_file = max(video_files, key=lambda f: f.get('height', 0))
            
            result = MediaResult(
                provider='pexels',
                type='video',
                url=video.get('url'),
                title=f"Pexels Video #{video.get('id')}",
                thumbnail=video.get('image'),
                description=None,
                tags=query_tags,  # Pexels doesn't provide tags
                author=video.get('user', {}).get('name'),
                license='Pexels License (Free to use)',
                duration=video.get('duration'),
                width=best_file.get('width'),
                height=best_file.get('height'),
                download_url=best_file.get('link'),
                relevance_score=self._calculate_relevance([], query_tags),
                metadata={
                    'video_id': video.get('id'),
                    'video_files': video_files,
                    'user_url': video.get('user', {}).get('url')
                }
            )
            results.append(result)
        
        return results
    
    def _parse_image_results(self, data: Dict[str, Any], query: Dict[str, Any]) -> List[MediaResult]:
        """Parse Pexels image API response"""
        results = []
        query_tags = self._extract_tags_from_query(query)
        
        for photo in data.get('photos', []):
            result = MediaResult(
                provider='pexels',
                type='image',
                url=photo.get('url'),
                title=photo.get('alt', f"Pexels Photo #{photo.get('id')}"),
                thumbnail=photo.get('src', {}).get('medium'),
                description=photo.get('alt'),
                tags=query_tags,
                author=photo.get('photographer'),
                license='Pexels License (Free to use)',
                width=photo.get('width'),
                height=photo.get('height'),
                download_url=photo.get('src', {}).get('original'),
                relevance_score=self._calculate_relevance([], query_tags),
                metadata={
                    'photo_id': photo.get('id'),
                    'avg_color': photo.get('avg_color'),
                    'photographer_url': photo.get('photographer_url'),
                    'sizes': photo.get('src', {})
                }
            )
            results.append(result)
        
        return results
    
    def get_metadata(self) -> Dict[str, Any]:
        """Get Pexels provider metadata"""
        return {
            'name': 'pexels',
            'display_name': 'Pexels',
            'description': 'Free stock videos and photos',
            'supported_types': self.supported_types,
            'website': 'https://www.pexels.com',
            'requires_api_key': True,
            'rate_limit': self.rate_limit,
            'license': 'Pexels License - Free for personal and commercial use'
        }