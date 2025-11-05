"""
Smart Media Search System
Main application entry point
"""
import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import json
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SmartMediaSearch:
    """Main orchestrator for the media search system"""
    
    def __init__(self, config_path: str = "config/config.json"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.query_processor = None
        self.provider_registry = None
        self.result_aggregator = None
        self.cache = None
        
    def _load_config(self) -> Dict[str, Any]:
        """Load system configuration"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning("Config not found, using defaults")
            return self._default_config()
    
    def _default_config(self) -> Dict[str, Any]:
        """Default configuration"""
        return {
            "llm": {
                "model": "phi3:mini",
                "endpoint": "http://localhost:11434",
                "temperature": 0.3
            },
            "cache": {
                "enabled": True,
                "ttl": 3600,
                "path": "data/cache"
            },
            "providers": {
                "pexels": {"enabled": True, "priority": 1},
                "pixabay": {"enabled": True, "priority": 2},
                "unsplash": {"enabled": True, "priority": 3},
                "freesound": {"enabled": True, "priority": 4}
            }
        }
    
    async def initialize(self):
        """Initialize all system components"""
        logger.info("Initializing Smart Media Search System...")
        
        # Import components (lazy loading)
        from core.query_processor import QueryProcessor
        from core.provider_registry import ProviderRegistry
        from core.result_aggregator import ResultAggregator
        from core.cache_manager import CacheManager
        
        # Initialize components
        self.cache = CacheManager(self.config['cache'])
        self.query_processor = QueryProcessor(self.config['llm'])
        self.provider_registry = ProviderRegistry(self.config['providers'])
        self.result_aggregator = ResultAggregator(self.provider_registry, self.cache)
        
        # Register providers
        await self.provider_registry.discover_providers()
        
        logger.info("System initialized successfully")
    
    async def search(self, 
                    query: str, 
                    content_types: Optional[List[str]] = None,
                    max_results: int = 20) -> Dict[str, Any]:
        """
        Main search method
        
        Args:
            query: User's natural language query
            content_types: Filter by content types (video, image, audio)
            max_results: Maximum number of results to return
            
        Returns:
            Structured search results
        """
        if not self.query_processor:
            await self.initialize()
        
        logger.info(f"Processing search query: {query}")
        start_time = datetime.now()
        
        try:
            # Step 1: Process query with LLM
            processed_query = await self.query_processor.process(query)
            logger.info(f"Processed query: {processed_query}")
            
            # Step 2: Check cache
            cache_key = self._generate_cache_key(processed_query)
            cached_result = await self.cache.get(cache_key)
            if cached_result:
                logger.info("Returning cached results")
                cached_result['from_cache'] = True
                return cached_result
            
            # Step 3: Filter content types
            if content_types:
                processed_query['content_types'] = content_types
            
            # Step 4: Search across providers
            results = await self.result_aggregator.search(
                processed_query,
                max_results=max_results
            )
            
            # Step 5: Format response
            response = self._format_response(
                query=query,
                processed_query=processed_query,
                results=results,
                search_time=(datetime.now() - start_time).total_seconds()
            )
            
            # Step 6: Cache results
            await self.cache.set(cache_key, response)
            
            return response
            
        except Exception as e:
            logger.error(f"Search error: {e}", exc_info=True)
            return {
                "error": str(e),
                "query": query,
                "results": []
            }
    
    def _generate_cache_key(self, processed_query: Dict[str, Any]) -> str:
        """Generate cache key from processed query"""
        import hashlib
        key_data = json.dumps(processed_query, sort_keys=True)
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def _format_response(self,
                        query: str,
                        processed_query: Dict[str, Any],
                        results: List[Dict[str, Any]],
                        search_time: float) -> Dict[str, Any]:
        """Format final response"""
        return {
            "query": query,
            "processed_query": processed_query,
            "results": results,
            "metadata": {
                "total_found": len(results),
                "search_time_seconds": round(search_time, 2),
                "providers_used": list(set(r.get('provider') for r in results)),
                "timestamp": datetime.now().isoformat()
            },
            "from_cache": False
        }
    
    async def get_suggestions(self, partial_query: str) -> List[str]:
        """Get query suggestions based on partial input"""
        if not self.query_processor:
            await self.initialize()
        return await self.query_processor.get_suggestions(partial_query)
    
    async def health_check(self) -> Dict[str, Any]:
        """Check system health"""
        if not self.provider_registry:
            await self.initialize()
            
        return {
            "status": "healthy",
            "providers": await self.provider_registry.health_check(),
            "cache": self.cache.get_stats() if self.cache else {},
            "timestamp": datetime.now().isoformat()
        }


# CLI Interface
async def main():
    """Simple CLI interface for testing"""
    import sys
    
    sms = SmartMediaSearch()
    await sms.initialize()
    
    if len(sys.argv) > 1:
        # Command line query
        query = " ".join(sys.argv[1:])
        result = await sms.search(query)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        # Interactive mode
        print("Smart Media Search System")
        print("=" * 50)
        print("Commands:")
        print("  search <query> - Search for media")
        print("  health - System health check")
        print("  exit - Exit")
        print()
        
        while True:
            try:
                user_input = input("> ").strip()
                
                if not user_input:
                    continue
                    
                if user_input.lower() == 'exit':
                    break
                    
                if user_input.lower() == 'health':
                    health = await sms.health_check()
                    print(json.dumps(health, indent=2))
                    continue
                
                if user_input.lower().startswith('search '):
                    query = user_input[7:]
                    result = await sms.search(query)
                    print(json.dumps(result, indent=2, ensure_ascii=False))
                else:
                    # Default to search
                    result = await sms.search(user_input)
                    print(json.dumps(result, indent=2, ensure_ascii=False))
                    
            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                print(f"Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())