#!/usr/bin/env python3
"""
Flask API server for web scraping functionality
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import subprocess
import json
import os
import sys
from pathlib import Path

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Get the directory where this script is located
BASE_DIR = Path(__file__).parent
SCRAPER_SCRIPT = BASE_DIR / "ruleready" / "webScraper" / "web_scraper_api.py"

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'message': 'Flask API server is running',
        'timestamp': __import__('datetime').datetime.now().isoformat()
    })

@app.route('/api/scrape', methods=['POST'])
def scrape_website():
    """Scrape a website and return structured data"""
    try:
        data = request.get_json()
        
        if not data or 'url' not in data:
            return jsonify({'error': 'URL is required'}), 400
        
        url = data['url'].strip()
        
        # Validate URL format
        if not url.startswith(('http://', 'https://')):
            return jsonify({'error': 'URL must start with http:// or https://'}), 400
        
        # Run the Python scraper
        try:
            result = subprocess.run([
                sys.executable,  # Use the same Python interpreter
                str(SCRAPER_SCRIPT),
                url
            ], 
            capture_output=True, 
            text=True, 
            timeout=30,  # 30 second timeout
            cwd=str(BASE_DIR)
            )
            
            if result.returncode != 0:
                return jsonify({
                    'error': 'Scraping failed',
                    'details': result.stderr
                }), 500
            
            # Parse the JSON output
            try:
                scraped_data = json.loads(result.stdout)
                
                # Check if there's an error in the scraped data
                if 'error' in scraped_data:
                    return jsonify({
                        'error': scraped_data['error'],
                        'details': 'Python scraper returned an error'
                    }), 500
                
                return jsonify(scraped_data)
                
            except json.JSONDecodeError as e:
                return jsonify({
                    'error': 'Failed to parse scraping results',
                    'details': f'JSON decode error: {str(e)}',
                    'raw_output': result.stdout[:500]  # First 500 chars for debugging
                }), 500
                
        except subprocess.TimeoutExpired:
            return jsonify({
                'error': 'Scraping timeout',
                'details': 'The website took too long to respond'
            }), 408
            
        except Exception as e:
            return jsonify({
                'error': 'Failed to run scraper',
                'details': str(e)
            }), 500
            
    except Exception as e:
        return jsonify({
            'error': 'Internal server error',
            'details': str(e)
        }), 500

@app.route('/api/test-scraper', methods=['GET'])
def test_scraper():
    """Test endpoint to verify the scraper is working"""
    try:
        # Test with a simple URL
        test_url = 'https://example.com'
        
        result = subprocess.run([
            sys.executable,
            str(SCRAPER_SCRIPT),
            test_url
        ], 
        capture_output=True, 
        text=True, 
        timeout=10,
        cwd=str(BASE_DIR)
        )
        
        if result.returncode == 0:
            try:
                data = json.loads(result.stdout)
                return jsonify({
                    'status': 'success',
                    'message': 'Scraper is working correctly',
                    'test_data': data
                })
            except json.JSONDecodeError:
                return jsonify({
                    'status': 'error',
                    'message': 'Scraper output is not valid JSON',
                    'raw_output': result.stdout[:200]
                }), 500
        else:
            return jsonify({
                'status': 'error',
                'message': 'Scraper failed',
                'error': result.stderr
            }), 500
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': 'Test failed',
            'error': str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("🚀 Starting Flask API server...")
    print(f"📁 Scraper script: {SCRAPER_SCRIPT}")
    print(f"📁 Base directory: {BASE_DIR}")
    print("🌐 API endpoints:")
    print("   - GET  /api/health - Health check")
    print("   - POST /api/scrape - Scrape website")
    print("   - GET  /api/test-scraper - Test scraper")
    print("🔗 Server will be available at: http://localhost:5001")
    
    app.run(debug=True, host='0.0.0.0', port=5001)
