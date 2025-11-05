"""
Pixabay Provider - implementation for Pixabay API
"""
import logging
from typing import Dict, Any, List
import aiohttp
from core.base_provider import BaseProvider, MediaResult

logger = logging.getLogger(__name__)


class PixabayProvider(BaseProvider):
    """Pixabay media provider for videos, images, and music"""
    
    BASE_URL = "https://pixabay.com/api"
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.supported_types = ['video', 'image', 'audio']
    
    async def search(self, query: Dict[str, Any], max_results: int = 20) -> List[MediaResult]:
        """Search Pixabay for media"""
        if not await self.check_rate_limit():
            return []
        
        if not self.api_key:
            logger.warning("Pixabay API key not configured")
            return []
        
        results = []
        content_types = query.get('content_types', ['video', 'image'])
        
        # Search videos
        if 'video' in content_types:
            video_results = await self._search_videos(query, max_results // 3)
            results.extend(video_results)
        
        # Search images
        if 'image' in content_types or 'photo' in content_types:
            image_results = await self._search_images(query, max_results // 3)
            results.extend(image_results)
        
        # Search music (if audio requested)
        if 'audio' in content_types or 'music' in content_types:
            # Note: Pixabay doesn't have dedicated music API endpoint
            # This is a placeholder for future implementation
            pass
        
        return results[:max_results]
    
    async def _search_videos(self, query: Dict[str, Any], max_results: int) -> List[MediaResult]:
        """Search for videos on Pixabay"""
        search_query = self._build_search_query(query)
        
        url = f"{self.BASE_URL}/videos/"
        params = {
            'key': self.api_key,
            'q': search_query,
            'per_page': min(max_results, 200),
            'safesearch': 'true'
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status != 200:
                        logger.error(f"Pixabay API error: {response.status}")
                        return []
                    
                    data = await response.json()
                    return self._parse_video_results(data, query)
                    
        except Exception as e:
            logger.error(f"Pixabay video search error: {e}")
            return []
    
    async def _search_images(self, query: Dict[str, Any], max_results: int) -> List[MediaResult]:
        """Search for images on Pixabay"""
        search_query = self._build_search_query(query)
        
        url = f"{self.BASE_URL}/"
        params = {
            'key': self.api_key,
            'q': search_query,
            'image_type': 'photo',
            'per_page': min(max_results, 200),
            'safesearch': 'true'
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status != 200:
                        logger.error(f"Pixabay API error: {response.status}")
                        return []
                    
                    data = await response.json()
                    return self._parse_image_results(data, query)
                    
        except Exception as e:
            logger.error(f"Pixabay image search error: {e}")
            return []
    
    def _build_search_query(self, query: Dict[str, Any]) -> str:
        """Build search query string"""
        tags = self._extract_tags_from_query(query)
        return ' '.join(tags[:5])
    
    def _parse_video_results(self, data: Dict[str, Any], query: Dict[str, Any]) -> List[MediaResult]:
        """Parse Pixabay video API response"""
        results = []
        query_tags = self._extract_tags_from_query(query)
        
        for video in data.get('hits', []):
            # Get best quality video
            videos = video.get('videos', {})
            best_video = videos.get('large') or videos.get('medium') or videos.get('small')
            
            if not best_video:
                continue
            
            # Extract tags
            tags = video.get('tags', '').split(', ')
            
            result = MediaResult(
                provider='pixabay',
                type='video',
                url=video.get('pageURL'),
                title=f"Pixabay Video - {', '.join(tags[:3])}",
                thumbnail=best_video.get('thumbnail'),
                description=None,
                tags=tags,
                author=video.get('user'),
                license='Pixabay License (Free to use)',
                duration=video.get('duration'),
                width=best_video.get('width'),
                height=best_video.get('height'),
                file_size=best_video.get('size'),
                download_url=best_video.get('url'),
                relevance_score=self._calculate_relevance(tags, query_tags),
                metadata={
                    'video_id': video.get('id'),
                    'views': video.get('views'),
                    'downloads': video.get('downloads'),
                    'likes': video.get('likes'),
                    'user_id': video.get('user_id')
                }
            )
            results.append(result)
        
        return results
    
    def _parse_image_results(self, data: Dict[str, Any], query: Dict[str, Any]) -> List[MediaResult]:
        """Parse Pixabay image API response"""
        results = []
        query_tags = self._extract_tags_from_query(query)
        
        for image in data.get('hits', []):
            tags = image.get('tags', '').split(', ')
            
            result = MediaResult(
                provider='pixabay',
                type='image',
                url=image.get('pageURL'),
                title=f"Pixabay Image - {', '.join(tags[:3])}",
                thumbnail=image.get('previewURL'),
                description=None,
                tags=tags,
                author=image.get('user'),
                license='Pixabay License (Free to use)',
                width=image.get('imageWidth'),
                height=image.get('imageHeight'),
                file_size=image.get('imageSize'),
                download_url=image.get('largeImageURL'),
                relevance_score=self._calculate_relevance(tags, query_tags),
                metadata={
                    'image_id': image.get('id'),
                    'views': image.get('views'),
                    'downloads': image.get('downloads'),
                    'likes': image.get('likes'),
                    'type': image.get('type')
                }
            )
            results.append(result)
        
        return results
    
    def get_metadata(self) -> Dict[str, Any]:
        """Get Pixabay provider metadata"""
        return {
            'name': 'pixabay',
            'display_name': 'Pixabay',
            'description': 'Free stock images, videos, and music',
            'supported_types': self.supported_types,
            'website': 'https://pixabay.com',
            'requires_api_key': True,
            'rate_limit': self.rate_limit,
            'license': 'Pixabay License - Free for commercial use, no attribution required'
        }