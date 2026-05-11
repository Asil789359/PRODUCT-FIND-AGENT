"""
Main product scraper that coordinates all platform-specific scrapers
"""

import asyncio
from typing import List, Dict, Any
from .amazon_scraper import AmazonScraper
from .flipkart_scraper import FlipkartScraper
from .meesho_scraper import MeeshoScraper
from .myntra_scraper import MyntraScraper
from .ajio_scraper import AjioScraper
from .shopify_scraper import ShopifyScraper
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ProductScraper:
    """Main scraper class that coordinates all platform scrapers"""
    
    def __init__(self):
        self.scrapers = {
            'amazon': AmazonScraper(),
            'flipkart': FlipkartScraper(),
            'meesho': MeeshoScraper(),
            'myntra': MyntraScraper(),
            'ajio': AjioScraper(),
            'shopify': ShopifyScraper()
        }
    
    async def search_all_platforms(self, product_name: str) -> List[Dict[str, Any]]:
        """
        Search for product across all platforms
        
        Args:
            product_name: Name of the product to search for
            
        Returns:
            List of product results from all platforms
        """
        logger.info(f"Searching for '{product_name}' across all platforms")
        
        # Create tasks for all platforms
        tasks = []
        for platform, scraper in self.scrapers.items():
            task = asyncio.create_task(
                self._safe_search(platform, scraper, product_name)
            )
            tasks.append(task)
        
        # Wait for all tasks to complete
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Combine all results
        all_products = []
        for result in results:
            if isinstance(result, list):
                all_products.extend(result)
            elif isinstance(result, Exception):
                logger.error(f"Search failed: {str(result)}")
        
        logger.info(f"Found {len(all_products)} total products")
        return all_products
    
    async def search_platform(self, platform: str, product_name: str) -> List[Dict[str, Any]]:
        """
        Search for product on a specific platform
        
        Args:
            platform: Platform name (amazon, flipkart, etc.)
            product_name: Name of the product to search for
            
        Returns:
            List of product results from the specified platform
        """
        if platform not in self.scrapers:
            raise ValueError(f"Unsupported platform: {platform}")
        
        scraper = self.scrapers[platform]
        return await self._safe_search(platform, scraper, product_name)
    
    async def _safe_search(self, platform: str, scraper, product_name: str) -> List[Dict[str, Any]]:
        """
        Safely search with error handling
        
        Args:
            platform: Platform name
            scraper: Scraper instance
            product_name: Product name to search
            
        Returns:
            List of products or empty list if error occurs
        """
        try:
            logger.info(f"Searching {platform} for '{product_name}'")
            results = await scraper.search(product_name)
            
            # Add platform info to each result
            for result in results:
                result['platform'] = platform
            
            logger.info(f"Found {len(results)} products on {platform}")
            return results
            
        except Exception as e:
            logger.error(f"Error searching {platform}: {str(e)}")
            return []
    
    def get_supported_platforms(self) -> List[str]:
        """Get list of supported platforms"""
        return list(self.scrapers.keys())
