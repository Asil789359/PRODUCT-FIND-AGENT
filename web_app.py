"""
Web interface for Product Price Comparison Agent
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import asyncio
import json
from datetime import datetime
from scrapers.product_scraper import ProductScraper
from utils.price_comparator import PriceComparator
from utils.logger import setup_logger

logger = setup_logger(__name__)

app = Flask(__name__)
CORS(app)

# Initialize components
scraper = ProductScraper()
comparator = PriceComparator()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/search', methods=['POST'])
def search_products():
    """API endpoint to search for products"""
    try:
        data = request.get_json()
        product_name = data.get('product_name', '').strip()
        
        if not product_name:
            return jsonify({'error': 'Product name is required'}), 400
        
        # Run async search
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            results = loop.run_until_complete(scraper.search_all_platforms(product_name))
            sorted_results = comparator.compare_prices(results)
            
            # Format response
            response = {
                'success': True,
                'product_name': product_name,
                'timestamp': datetime.now().isoformat(),
                'total_results': len(sorted_results),
                'products': sorted_results
            }
            
            return jsonify(response)
            
        finally:
            loop.close()
            
    except Exception as e:
        logger.error(f"Error in search API: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/platforms', methods=['GET'])
def get_platforms():
    """Get list of supported platforms"""
    try:
        platforms = scraper.get_supported_platforms()
        return jsonify({
            'success': True,
            'platforms': platforms
        })
    except Exception as e:
        logger.error(f"Error getting platforms: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/compare', methods=['POST'])
def compare_specific():
    """Compare products on specific platforms"""
    try:
        data = request.get_json()
        product_name = data.get('product_name', '').strip()
        platforms = data.get('platforms', [])
        
        if not product_name:
            return jsonify({'error': 'Product name is required'}), 400
        
        if not platforms:
            return jsonify({'error': 'At least one platform is required'}), 400
        
        # Run async search for specific platforms
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            all_results = []
            for platform in platforms:
                results = loop.run_until_complete(scraper.search_platform(platform, product_name))
                all_results.extend(results)
            
            sorted_results = comparator.compare_prices(all_results)
            
            response = {
                'success': True,
                'product_name': product_name,
                'platforms_searched': platforms,
                'timestamp': datetime.now().isoformat(),
                'total_results': len(sorted_results),
                'products': sorted_results
            }
            
            return jsonify(response)
            
        finally:
            loop.close()
            
    except Exception as e:
        logger.error(f"Error in compare API: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
