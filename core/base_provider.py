"""
Base Provider - abstract base class for all media providers
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class MediaResult:
    """Standardized media result structure"""
    provider: str
    type: str  # video, image, audio
    url: str
    title: str
    thumbnail: Optional[str] = None
    description: Optional[str] = None
    tags: List[str] = None
    author: Optional[str] = None
    license: Optional[str] = None
    duration: Optional[int] = None  # seconds for video/audio
    width: Optional[int] = None
    height: Optional[int] = None
    file_size: Optional[int] = None
    download_url: Optional[str] = None
    relevance_score: float = 0.0
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.metadata is None:
            self.metadata = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'provider': self.provider,
            'type': self.type,
            'url': self.url,
            'title': self.title,
            'thumbnail': self.thumbnail,
            'description': self.description,
            'tags': self.tags,
            'author': self.author,
            'license': self.license,
            'duration': self.duration,
            'dimensions': {
                'width': self.width,
                'height': self.height
            } if self.width and self.height else None,
            'file_size': self.file_size,
            'download_url': self.download_url,
            'relevance_score': self.relevance_score,
            'metadata': self.metadata
        }


class BaseProvider(ABC):
    """Abstract base class for all media providers"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.name = self.__class__.__name__.replace('Provider', '').lower()
        self.enabled = config.get('enabled', True)
        self.api_key = config.get('api_key')
        self.rate_limit = config.get('rate_limit', 100)
        self.priority = config.get('priority', 10)
        self.supported_types = config.get('supported_types', [])
        
        # Rate limiting tracking
        self._request_count = 0
        self._last_reset = datetime.now()
    
    @abstractmethod
    async def search(self, 
                    query: Dict[str, Any], 
                    max_results: int = 20) -> List[MediaResult]:
        """
        Search for media on this provider
        
        Args:
            query: Structured query from QueryProcessor
            max_results: Maximum number of results to return
            
        Returns:
            List of MediaResult objects
        """
        pass
    
    @abstractmethod
    def get_metadata(self) -> Dict[str, Any]:
        """
        Get provider metadata
        
        Returns:
            Dictionary with provider information
        """
        pass
    
    def validate_query(self, query: Dict[str, Any]) -> bool:
        """
        Validate if this provider can handle the query
        
        Args:
            query: Structured query
            
        Returns:
            True if provider can handle this query
        """
        if not self.enabled:
            return False
        
        # Check if content type is supported
        content_types = query.get('content_types', [])
        if content_types and self.supported_types:
            return any(ct in self.supported_types for ct in content_types)
        
        return True
    
    async def check_rate_limit(self) -> bool:
        """
        Check if rate limit allows new requests
        
        Returns:
            True if request is allowed
        """
        # Reset counter every hour
        now = datetime.now()
        if (now - self._last_reset).seconds > 3600:
            self._request_count = 0
            self._last_reset = now
        
        if self._request_count >= self.rate_limit:
            logger.warning(f"{self.name}: Rate limit reached")
            return False
        
        self._request_count += 1
        return True
    
    def _extract_tags_from_query(self, query: Dict[str, Any]) -> List[str]:
        """
        Extract search tags from structured query
        
        Args:
            query: Structured query
            
        Returns:
            List of tags to search for
        """
        tags = []
        
        # Primary tags
        if 'suggested_tags' in query:
            tags.extend(query['suggested_tags'].get('primary', []))
            tags.extend(query['suggested_tags'].get('secondary', [])[:3])
        
        # Main concepts as fallback
        if not tags and 'main_concepts' in query:
            tags.extend(query['main_concepts'])
        
        return tags[:10]  # Limit to 10 tags
    
    def _calculate_relevance(self, 
                            result_tags: List[str], 
                            query_tags: List[str]) -> float:
        """
        Calculate relevance score based on tag matching
        
        Args:
            result_tags: Tags from the result
            query_tags: Tags from the query
            
        Returns:
            Relevance score between 0 and 1
        """
        if not query_tags or not result_tags:
            return 0.5
        
        # Normalize tags
        result_tags_lower = [t.lower() for t in result_tags if t]
        query_tags_lower = [t.lower() for t in query_tags if t]
        
        # Count matches
        matches = sum(1 for qt in query_tags_lower if qt in result_tags_lower)
        
        # Calculate score
        score = matches / len(query_tags_lower)
        return min(score, 1.0)
    
    async def get_health(self) -> Dict[str, Any]:
        """
        Check provider health
        
        Returns:
            Health status dictionary
        """
        return {
            'name': self.name,
            'enabled': self.enabled,
            'status': 'healthy' if self.enabled else 'disabled',
            'rate_limit': {
                'limit': self.rate_limit,
                'used': self._request_count,
                'remaining': max(0, self.rate_limit - self._request_count)
            },
            'supported_types': self.supported_types
        }