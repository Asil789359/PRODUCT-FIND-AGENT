#!/usr/bin/env python3
"""
Product Price Comparison Agent
Searches across Amazon, Flipkart, Meesho, Myntra, Ajio, and Shopify
"""

import asyncio
import sys
from colorama import init, Fore, Style
from tabulate import tabulate
from datetime import datetime

# Initialize colorama for colored output
init()

from scrapers.product_scraper import ProductScraper
from utils.price_comparator import PriceComparator
from utils.logger import setup_logger

logger = setup_logger(__name__)

def print_banner():
    """Print application banner"""
    banner = f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════════╗
║                    PRODUCT PRICE FINDER AGENT                  ║
║              Find Best Deals Across Multiple Platforms         ║
╚══════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""
    print(banner)

def print_results(results):
    """Print search results in a formatted table"""
    if not results:
        print(f"{Fore.YELLOW}No products found matching your search.{Style.RESET_ALL}")
        return
    
    print(f"\n{Fore.GREEN}🔍 Search Results ({len(results)} products found):{Style.RESET_ALL}")
    print("-" * 80)
    
    table_data = []
    for i, product in enumerate(results, 1):
        table_data.append([
            i,
            product['platform'].upper(),
            product['name'][:50] + '...' if len(product['name']) > 50 else product['name'],
            f"₹{product['price']:.2f}",
            product['rating'] if product['rating'] else 'N/A',
            product['availability'][:15]
        ])
    
    headers = ['#', 'Platform', 'Product Name', 'Price', 'Rating', 'Availability']
    print(tabulate(table_data, headers=headers, tablefmt='grid'))
    
    print(f"\n{Fore.CYAN}📊 Price Summary:{Style.RESET_ALL}")
    if results:
        prices = [r['price'] for r in results if r['price'] > 0]
        if prices:
            cheapest = min(results, key=lambda x: x['price'])
            print(f"💰 Lowest Price: ₹{cheapest['price']:.2f} on {cheapest['platform'].upper()}")
            print(f"📈 Price Range: ₹{min(prices):.2f} - ₹{max(prices):.2f}")

def get_product_links(results):
    """Get product links for user selection"""
    print(f"\n{Fore.YELLOW}🔗 Product Links:{Style.RESET_ALL}")
    for i, product in enumerate(results, 1):
        print(f"{i}. {product['platform'].upper()}: {product['name'][:60]}...")
        print(f"   💰 Price: ₹{product['price']:.2f}")
        print(f"   🔗 Link: {product['link']}")
        print(f"   ⭐ Rating: {product['rating'] if product['rating'] else 'N/A'}")
        print("-" * 80)

async def main():
    """Main application entry point"""
    print_banner()
    
    # Initialize scraper and comparator
    scraper = ProductScraper()
    comparator = PriceComparator()
    
    try:
        while True:
            print(f"\n{Fore.YELLOW}Enter product name to search (or 'quit' to exit):{Style.RESET_ALL}", end=" ")
            product_name = input().strip()
            
            if product_name.lower() in ['quit', 'exit', 'q']:
                print(f"{Fore.GREEN}Thank you for using Product Price Finder!{Style.RESET_ALL}")
                break
            
            if not product_name:
                print(f"{Fore.RED}Please enter a valid product name.{Style.RESET_ALL}")
                continue
            
            print(f"\n{Fore.BLUE}🔍 Searching for '{product_name}' across all platforms...{Style.RESET_ALL}")
            
            # Search across all platforms
            results = await scraper.search_all_platforms(product_name)
            
            # Compare and sort by price
            sorted_results = comparator.compare_prices(results)
            
            # Display results
            print_results(sorted_results)
            
            if sorted_results:
                print(f"\n{Fore.YELLOW}Would you like to see product links? (y/n):{Style.RESET_ALL}", end=" ")
                show_links = input().strip().lower()
                
                if show_links in ['y', 'yes']:
                    get_product_links(sorted_results[:5])  # Show top 5 results
                
                print(f"\n{Fore.YELLOW}Search for another product? (y/n):{Style.RESET_ALL}", end=" ")
                continue_search = input().strip().lower()
                
                if continue_search not in ['y', 'yes']:
                    break
    
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Search interrupted by user.{Style.RESET_ALL}")
    except Exception as e:
        logger.error(f"An error occurred: {str(e)}")
        print(f"{Fore.RED}An error occurred. Please try again.{Style.RESET_ALL}")

if __name__ == "__main__":
    asyncio.run(main())
