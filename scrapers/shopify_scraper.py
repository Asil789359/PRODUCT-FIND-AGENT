"""
Shopify product scraper - searches across popular Shopify stores
"""

import asyncio
import re
from typing import List, Dict, Any
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ShopifyScraper:
    """Shopify product scraper using Selenium"""
    
    def __init__(self):
        # List of popular Shopify stores to search
        self.stores = [
            "https://www.nykaa.com",
            "https://www.tatacliq.com", 
            "https://www.croma.com",
            "https://www.reliancedigital.in"
        ]
        self.driver = None
        self.ua = UserAgent()
    
    async def _setup_driver(self):
        """Setup Chrome WebDriver with options"""
        if self.driver is None:
            options = Options()
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--window-size=1920,1080')
            options.add_argument(f'--user-agent={self.ua.random}')
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    async def search(self, product_name: str) -> List[Dict[str, Any]]:
        """
        Search for products across Shopify stores
        
        Args:
            product_name: Name of the product to search for
            
        Returns:
            List of product dictionaries with details
        """
        try:
            await self._setup_driver()
            
            all_products = []
            
            # Search across multiple stores
            for store_url in self.stores:
                try:
                    products = await self._search_store(store_url, product_name)
                    all_products.extend(products)
                except Exception as e:
                    logger.error(f"Error searching {store_url}: {str(e)}")
                    continue
            
            logger.info(f"Found {len(all_products)} total products across Shopify stores")
            return all_products[:10]  # Limit to top 10 results
            
        except Exception as e:
            logger.error(f"Error searching Shopify stores: {str(e)}")
            return []
    
    async def _search_store(self, store_url: str, product_name: str) -> List[Dict[str, Any]]:
        """Search a specific Shopify store"""
        try:
            # Construct search URL
            search_url = f"{store_url}/search?q={product_name.replace(' ', '%20')}"
            
            logger.info(f"Searching {store_url} for: {product_name}")
            self.driver.get(search_url)
            
            # Wait for search results to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.product-item, .product-card, .grid__item"))
            )
            
            # Parse page source
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Extract product information
            products = []
            
            # Try different selectors for product items
            product_elements = (
                soup.find_all("div", class_=re.compile(r"product-item|product-card|grid__item")) or
                soup.find_all("li", class_=re.compile(r"product-item|product-card")) or
                soup.find_all("article", class_=re.compile(r"product"))
            )
            
            for element in product_elements[:5]:  # Limit to 5 results per store
                product = self._extract_product_info(element, store_url)
                if product:
                    products.append(product)
            
            logger.info(f"Found {len(products)} products on {store_url}")
            return products
            
        except Exception as e:
            logger.error(f"Error searching {store_url}: {str(e)}")
            return []
    
    def _extract_product_info(self, element, store_url: str) -> Dict[str, Any]:
        """Extract product information from a search result element"""
        try:
            # Product name - try multiple selectors
            name_elem = (
                element.find("h2", class_=re.compile(r"product-title|product-name")) or
                element.find("h3", class_=re.compile(r"product-title|product-name")) or
                element.find("a", class_=re.compile(r"product-title|product-name")) or
                element.find("div", class_=re.compile(r"product-title|product-name"))
            )
            
            if not name_elem:
                # Fallback to any link within the product element
                name_elem = element.find("a")
            
            name = name_elem.get_text(strip=True) if name_elem else "Unknown Product"
            
            # Price - try multiple selectors
            price_elem = (
                element.find("span", class_=re.compile(r"price|money")) or
                element.find("div", class_=re.compile(r"price|money")) or
                element.find("p", class_=re.compile(r"price|money"))
            )
            
            price = 0.0
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                price = self._extract_price(price_text)
            
            # Rating - many Shopify stores don't show ratings in search
            rating = ""
            
            # Product link
            link_elem = element.find("a")
            link = ""
            if link_elem and link_elem.get("href"):
                if link_elem["href"].startswith("http"):
                    link = link_elem["href"]
                else:
                    link = store_url + link_elem["href"]
            
            # Availability
            availability = "In Stock"  # Default assumption
            
            # Store name from URL
            store_name = store_url.replace("https://www.", "").replace("https://", "").split("/")[0]
            
            return {
                'name': name,
                'price': price,
                'rating': rating,
                'link': link,
                'availability': availability,
                'store': store_name  # Additional field for Shopify stores
            }
            
        except Exception as e:
            logger.error(f"Error extracting product info: {str(e)}")
            return None
    
    def _extract_price(self, price_text: str) -> float:
        """Extract numeric price from price text"""
        try:
            # Remove currency symbols and convert to float
            price_clean = re.sub(r'[^\d.]', '', price_text)
            if price_clean:
                return float(price_clean)
        except:
            pass
        return 0.0
    
    def __del__(self):
        """Cleanup WebDriver"""
        if self.driver:
            self.driver.quit()
