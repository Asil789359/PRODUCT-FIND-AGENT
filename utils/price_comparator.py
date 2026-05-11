"""
Price comparison utility for analyzing and sorting products
"""

from typing import List, Dict, Any
import statistics
from utils.logger import setup_logger

logger = setup_logger(__name__)

class PriceComparator:
    """Utility class for comparing and analyzing product prices"""
    
    def __init__(self):
        pass
    
    def compare_prices(self, products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Compare and sort products by price
        
        Args:
            products: List of product dictionaries
            
        Returns:
            Sorted list of products by price (lowest to highest)
        """
        try:
            # Filter out products with invalid prices
            valid_products = [p for p in products if p.get('price', 0) > 0]
            
            if not valid_products:
                logger.warning("No valid products with prices found")
                return products
            
            # Sort by price (lowest to highest)
            sorted_products = sorted(valid_products, key=lambda x: x['price'])
            
            # Add price analysis
            self._add_price_analysis(sorted_products)
            
            logger.info(f"Sorted {len(sorted_products)} products by price")
            return sorted_products
            
        except Exception as e:
            logger.error(f"Error comparing prices: {str(e)}")
            return products
    
    def _add_price_analysis(self, products: List[Dict[str, Any]]):
        """Add price analysis information to products"""
        try:
            if not products:
                return
            
            prices = [p['price'] for p in products]
            
            # Calculate statistics
            min_price = min(prices)
            max_price = max(prices)
            avg_price = statistics.mean(prices)
            median_price = statistics.median(prices)
            
            # Add analysis to each product
            for i, product in enumerate(products):
                price = product['price']
                
                # Price difference from average
                price_diff_percent = ((price - avg_price) / avg_price) * 100
                product['price_diff_from_avg'] = round(price_diff_percent, 2)
                
                # Price rank
                product['price_rank'] = i + 1
                
                # Best deal indicator
                if price == min_price:
                    product['is_best_deal'] = True
                else:
                    product['is_best_deal'] = False
                
                # Price category
                if price <= avg_price * 0.8:
                    product['price_category'] = 'Great Deal'
                elif price <= avg_price:
                    product['price_category'] = 'Good Deal'
                elif price <= avg_price * 1.2:
                    product['price_category'] = 'Fair Price'
                else:
                    product['price_category'] = 'Expensive'
            
            # Add summary statistics
            if products:
                products[0]['price_summary'] = {
                    'min_price': min_price,
                    'max_price': max_price,
                    'avg_price': round(avg_price, 2),
                    'median_price': round(median_price, 2),
                    'price_range': max_price - min_price
                }
            
        except Exception as e:
            logger.error(f"Error adding price analysis: {str(e)}")
    
    def filter_by_price_range(self, products: List[Dict[str, Any]], 
                             min_price: float = 0, max_price: float = float('inf')) -> List[Dict[str, Any]]:
        """
        Filter products by price range
        
        Args:
            products: List of product dictionaries
            min_price: Minimum price filter
            max_price: Maximum price filter
            
        Returns:
            Filtered list of products
        """
        try:
            filtered = [
                p for p in products 
                if min_price <= p.get('price', 0) <= max_price
            ]
            
            logger.info(f"Filtered {len(filtered)} products in price range {min_price}-{max_price}")
            return filtered
            
        except Exception as e:
            logger.error(f"Error filtering by price range: {str(e)}")
            return products
    
    def get_best_deals(self, products: List[Dict[str, Any]], count: int = 5) -> List[Dict[str, Any]]:
        """
        Get the best deals (lowest prices)
        
        Args:
            products: List of product dictionaries
            count: Number of best deals to return
            
        Returns:
            List of best deal products
        """
        try:
            # Sort by price and get top deals
            sorted_products = sorted(products, key=lambda x: x.get('price', float('inf')))
            best_deals = sorted_products[:count]
            
            logger.info(f"Found {len(best_deals)} best deals")
            return best_deals
            
        except Exception as e:
            logger.error(f"Error getting best deals: {str(e)}")
            return []
    
    def compare_similar_products(self, products: List[Dict[str, Any]], 
                               similarity_threshold: float = 0.7) -> List[Dict[str, Any]]:
        """
        Group and compare similar products
        
        Args:
            products: List of product dictionaries
            similarity_threshold: Threshold for product name similarity
            
        Returns:
            List of products with similarity groups
        """
        try:
            # This is a simplified similarity check
            # In a real implementation, you might use more sophisticated NLP
            grouped_products = []
            processed_names = set()
            
            for product in products:
                product_name = product.get('name', '').lower()
                
                # Skip if already processed
                if product_name in processed_names:
                    continue
                
                # Find similar products
                similar_products = [product]
                processed_names.add(product_name)
                
                for other_product in products:
                    if other_product == product:
                        continue
                    
                    other_name = other_product.get('name', '').lower()
                    if other_name in processed_names:
                        continue
                    
                    # Simple similarity check (contains common words)
                    similarity = self._calculate_similarity(product_name, other_name)
                    if similarity >= similarity_threshold:
                        similar_products.append(other_product)
                        processed_names.add(other_name)
                
                # Add group info
                for i, prod in enumerate(similar_products):
                    prod['similarity_group'] = len(grouped_products)
                    prod['group_size'] = len(similar_products)
                    prod['best_in_group'] = (i == 0)  # First one is cheapest (after sorting)
                
                grouped_products.extend(similar_products)
            
            logger.info(f"Grouped {len(products)} products into similarity groups")
            return grouped_products
            
        except Exception as e:
            logger.error(f"Error comparing similar products: {str(e)}")
            return products
    
    def _calculate_similarity(self, name1: str, name2: str) -> float:
        """Calculate similarity between two product names"""
        try:
            # Simple word-based similarity
            words1 = set(name1.split())
            words2 = set(name2.split())
            
            if not words1 or not words2:
                return 0.0
            
            intersection = words1.intersection(words2)
            union = words1.union(words2)
            
            return len(intersection) / len(union) if union else 0.0
            
        except:
            return 0.0
