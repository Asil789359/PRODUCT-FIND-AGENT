"""
Flipkart product scraper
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

class FlipkartScraper:
    """Flipkart product scraper using Selenium"""
    
    def __init__(self):
        self.base_url = "https://www.flipkart.com"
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
        Search for products on Flipkart
        
        Args:
            product_name: Name of the product to search for
            
        Returns:
            List of product dictionaries with details
        """
        try:
            await self._setup_driver()
            
            # Construct search URL
            search_url = f"{self.base_url}/search?q={product_name.replace(' ', '%20')}&otracker=search&otracker1=search&marketplace=FLIPKART"
            
            logger.info(f"Searching Flipkart for: {product_name}")
            self.driver.get(search_url)
            
            # Wait for search results to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div._1YokD2"))
            )
            
            # Parse page source
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Extract product information
            products = []
            product_elements = soup.find_all("div", class_="_1AtVbE")
            
            for element in product_elements[:10]:  # Limit to top 10 results
                product = self._extract_product_info(element)
                if product:
                    products.append(product)
            
            logger.info(f"Found {len(products)} products on Flipkart")
            return products
            
        except Exception as e:
            logger.error(f"Error searching Flipkart: {str(e)}")
            return []
    
    def _extract_product_info(self, element) -> Dict[str, Any]:
        """Extract product information from a search result element"""
        try:
            # Product name
            name_elem = element.find("a", class_="IRpwTa")
            if not name_elem:
                name_elem = element.find("div", class_="_4rR01T")
            
            name = name_elem.get_text(strip=True) if name_elem else "Unknown Product"
            
            # Price
            price_elem = element.find("div", class_="_30jeq3")
            if not price_elem:
                price_elem = element.find("div", attrs={"class": re.compile(r"_30jeq3")})
            
            price = 0.0
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                price = self._extract_price(price_text)
            
            # Rating
            rating_elem = element.find("div", class_="_3LWZlK")
            rating = ""
            if rating_elem:
                rating_text = rating_elem.get_text(strip=True)
                rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                if rating_match:
                    rating = rating_match.group(1)
            
            # Product link
            link_elem = element.find("a", class_="IRpwTa")
            if not link_elem:
                link_elem = element.find("a", class_="_1fQZEK")
            
            link = ""
            if link_elem and link_elem.get("href"):
                if link_elem["href"].startswith("http"):
                    link = link_elem["href"]
                else:
                    link = self.base_url + link_elem["href"]
            
            # Availability
            availability_elem = element.find("div", class_="_3XINqA")
            availability = "In Stock"
            if availability_elem:
                availability_text = availability_elem.get_text(strip=True).lower()
                if "out of stock" in availability_text or "sold out" in availability_text:
                    availability = "Out of Stock"
            
            return {
                'name': name,
                'price': price,
                'rating': rating,
                'link': link,
                'availability': availability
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
