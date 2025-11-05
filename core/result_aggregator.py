"""
Result Aggregator - aggregates and ranks results from multiple providers
"""
import logging
import asyncio
from typing import Dict, Any, List
from core.provider_registry import ProviderRegistry
from core.cache_manager import CacheManager
from core.base_provider import MediaResult

logger = logging.getLogger(__name__)


class ResultAggregator:
    """Aggregates results from multiple providers"""
    
    def __init__(self, 
                 provider_registry: ProviderRegistry,
                 cache_manager: CacheManager):
        self.registry = provider_registry
        self.cache = cache_manager
    
    async def search(self, 
                    query: Dict[str, Any], 
                    max_results: int = 20) -> List[Dict[str, Any]]:
        """
        Search across multiple providers and aggregate results
        
        Args:
            query: Structured query
            max_results: Maximum number of results to return
            
        Returns:
            List of aggregated and ranked results
        """
        # Get suitable providers
        providers = self.registry.get_providers_for_query(query)
        
        if not providers:
            logger.warning("No suitable providers found for query")
            return []
        
        logger.info(f"Using {len(providers)} providers: {[p.name for p in providers]}")
        
        # Search all providers in parallel
        tasks = []
        for provider in providers:
            task = self._search_provider(provider, query, max_results)
            tasks.append(task)
        
        # Wait for all searches to complete
        results_by_provider = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Flatten and filter results
        all_results = []
        for i, results in enumerate(results_by_provider):
            if isinstance(results, Exception):
                logger.error(f"Provider {providers[i].name} failed: {results}")
                continue
            
            if results:
                all_results.extend(results)
        
        logger.info(f"Found {len(all_results)} total results")
        
        # Deduplicate
        all_results = self._deduplicate(all_results)
        
        # Rank results
        ranked = self._rank_results(all_results, query)
        
        # Convert to dict and limit
        return [r.to_dict() for r in ranked[:max_results]]
    
    async def _search_provider(self, 
                               provider, 
                               query: Dict[str, Any], 
                               max_results: int) -> List[MediaResult]:
        """
        Search a single provider with error handling
        
        Args:
            provider: Provider instance
            query: Structured query
            max_results: Maximum results
            
        Returns:
            List of MediaResult objects
        """
        try:
            logger.info(f"Searching {provider.name}...")
            results = await provider.search(query, max_results)
            logger.info(f"{provider.name} returned {len(results)} results")
            return results
        except Exception as e:
            logger.error(f"Error searching {provider.name}: {e}", exc_info=True)
            return []
    
    def _deduplicate(self, results: List[MediaResult]) -> List[MediaResult]:
        """
        Remove duplicate results (same URL or very similar)
        
        Args:
            results: List of results
            
        Returns:
            Deduplicated list
        """
        seen_urls = set()
        unique = []
        
        for result in results:
            if result.url not in seen_urls:
                seen_urls.add(result.url)
                unique.append(result)
        
        return unique
    
    def _rank_results(self, 
                     results: List[MediaResult], 
                     query: Dict[str, Any]) -> List[MediaResult]:
        """
        Rank results by relevance
        
        Args:
            results: List of results
            query: Original query
            
        Returns:
            Sorted list of results
        """
        # Sort by relevance score (descending) and provider priority
        results.sort(
            key=lambda r: (r.relevance_score, -r.metadata.get('provider_priority', 10)),
            reverse=True
        )
        
        return results
    
    def _calculate_diversity_bonus(self, results: List[MediaResult]) -> List[MediaResult]:
        """
        Add diversity bonus to promote variety in results
        
        Args:
            results: List of results
            
        Returns:
            Results with adjusted scores
        """
        provider_count = {}
        
        for result in results:
            provider = result.provider
            provider_count[provider] = provider_count.get(provider, 0) + 1
            
            # Reduce score for overrepresented providers
            if provider_count[provider] > 3:
                result.relevance_score *= 0.9
        
        return results