"""
Web scrapers package for product price comparison
"""

from .product_scraper import ProductScraper
from .amazon_scraper import AmazonScraper
from .flipkart_scraper import FlipkartScraper
from .meesho_scraper import MeeshoScraper
from .myntra_scraper import MyntraScraper
from .ajio_scraper import AjioScraper
from .shopify_scraper import ShopifyScraper

__all__ = [
    'ProductScraper',
    'AmazonScraper',
    'FlipkartScraper',
    'MeeshoScraper',
    'MyntraScraper',
    'AjioScraper',
    'ShopifyScraper'
]
