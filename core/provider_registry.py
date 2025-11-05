"""
Provider Registry - manages all media providers
"""
import logging
from typing import Dict, Any, List, Type
from core.base_provider import BaseProvider
import importlib
import os
from pathlib import Path

logger = logging.getLogger(__name__)


class ProviderRegistry:
    """Registry for managing media providers"""
    
    def __init__(self, config: Dict[str, Dict[str, Any]]):
        self.config = config
        self.providers: Dict[str, BaseProvider] = {}
    
    async def discover_providers(self):
        """Discover and initialize all providers"""
        logger.info("Discovering providers...")
        
        # Built-in providers
        builtin_providers = {
            'pexels': 'providers.pexels_provider.PexelsProvider',
            'pixabay': 'providers.pixabay_provider.PixabayProvider',
            'unsplash': 'providers.unsplash_provider.UnsplashProvider',
            'freesound': 'providers.freesound_provider.FreesoundProvider'
        }
        
        for name, class_path in builtin_providers.items():
            if name not in self.config:
                logger.warning(f"Provider {name} not in config, skipping")
                continue
            
            try:
                provider_config = self.config[name]
                if not provider_config.get('enabled', False):
                    logger.info(f"Provider {name} is disabled")
                    continue
                
                # Import and instantiate provider
                module_path, class_name = class_path.rsplit('.', 1)
                module = importlib.import_module(module_path)
                provider_class = getattr(module, class_name)
                
                provider = provider_class(provider_config)
                self.providers[name] = provider
                
                logger.info(f"Registered provider: {name}")
                
            except ImportError as e:
                logger.error(f"Failed to import provider {name}: {e}")
            except Exception as e:
                logger.error(f"Failed to initialize provider {name}: {e}")
        
        # Discover custom providers from providers/ directory
        await self._discover_custom_providers()
        
        logger.info(f"Total providers registered: {len(self.providers)}")
    
    async def _discover_custom_providers(self):
        """Discover custom provider plugins"""
        providers_dir = Path('providers')
        if not providers_dir.exists():
            return
        
        for file in providers_dir.glob('*_provider.py'):
            if file.name.startswith('__'):
                continue
            
            provider_name = file.stem.replace('_provider', '')
            
            # Skip if already loaded or not in config
            if provider_name in self.providers or provider_name not in self.config:
                continue
            
            try:
                module_name = f"providers.{file.stem}"
                module = importlib.import_module(module_name)
                
                # Find provider class
                for attr_name in dir(module):
                    attr = getattr(module, attr_name)
                    if (isinstance(attr, type) and 
                        issubclass(attr, BaseProvider) and 
                        attr != BaseProvider):
                        
                        provider_config = self.config[provider_name]
                        provider = attr(provider_config)
                        self.providers[provider_name] = provider
                        logger.info(f"Loaded custom provider: {provider_name}")
                        break
                        
            except Exception as e:
                logger.error(f"Failed to load custom provider {provider_name}: {e}")
    
    def get_providers_for_query(self, query: Dict[str, Any]) -> List[BaseProvider]:
        """
        Get list of providers that can handle this query
        
        Args:
            query: Structured query
            
        Returns:
            List of suitable providers, sorted by priority
        """
        suitable = []
        
        for provider in self.providers.values():
            if provider.validate_query(query):
                suitable.append(provider)
        
        # Sort by priority (lower number = higher priority)
        suitable.sort(key=lambda p: p.priority)
        
        return suitable
    
    def get_provider(self, name: str) -> BaseProvider:
        """
        Get specific provider by name
        
        Args:
            name: Provider name
            
        Returns:
            Provider instance or None
        """
        return self.providers.get(name)
    
    def get_all_providers(self) -> List[BaseProvider]:
        """Get all registered providers"""
        return list(self.providers.values())
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Check health of all providers
        
        Returns:
            Health status for all providers
        """
        health = {}
        
        for name, provider in self.providers.items():
            try:
                health[name] = await provider.get_health()
            except Exception as e:
                health[name] = {
                    'name': name,
                    'status': 'error',
                    'error': str(e)
                }
        
        return health
    
    def get_supported_types(self) -> List[str]:
        """Get all supported content types across providers"""
        types = set()
        for provider in self.providers.values():
            types.update(provider.supported_types)
        return list(types)