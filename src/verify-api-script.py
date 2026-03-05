"""
API Verification Script
Test if your Product API is working correctly with images and links

Usage:
1. Make sure your API is running: uvicorn app.main:app --reload --port 8000
2. Run this script: python verify_api.py

Author: Peirui Tang
Date: 2025-11-16
"""

import requests
import json

API_URL = "http://localhost:8000"

def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70)

def print_success(text):
    """Print success message"""
    print(f"✅ {text}")

def print_error(text):
    """Print error message"""
    print(f"❌ {text}")

def print_info(text):
    """Print info message"""
    print(f"ℹ️  {text}")

def test_health():
    """Test 1: Health check"""
    print_header("Test 1: Backend Health Check")
    
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        
        if response.status_code == 200:
            print_success("Backend is running")
            print_info(f"Response: {response.json()}")
            return True
        else:
            print_error(f"Backend returned status {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to backend")
        print_info("Make sure to run: uvicorn app.main:app --reload --port 8000")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        return False

def test_search_api():
    """Test 2: Search API"""
    print_header("Test 2: Search API")
    
    try:
        response = requests.get(
            f"{API_URL}/api/items/search",
            params={"q": "jacket", "top_k": 3},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            
            print_success(f"Search API working - Found {len(items)} items")
            
            if items:
                # Check first item
                item = items[0]
                print("\n📦 Sample Item:")
                print(f"   Name: {item.get('name')}")
                print(f"   Brand: {item.get('brand')}")
                print(f"   Price: ${item.get('price')}")
                
                # Check for image_url
                if item.get('image_url'):
                    print_success(f"Has image_url: {item['image_url'][:60]}...")
                else:
                    print_error("Missing image_url!")
                
                # Check for buy_link
                if item.get('buy_link'):
                    print_success(f"Has buy_link: {item['buy_link'][:60]}...")
                else:
                    print_error("Missing buy_link!")
                
                return bool(item.get('image_url') and item.get('buy_link'))
            else:
                print_error("No items returned")
                return False
        else:
            print_error(f"API returned status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Search API failed: {e}")
        return False

def test_outfit_api():
    """Test 3: Outfit Mapping API"""
    print_header("Test 3: Outfit Mapping API")
    
    try:
        payload = {
            "outfit_description": "casual winter outfit with jacket",
            "top_k": 3
        }
        
        response = requests.post(
            f"{API_URL}/api/items/map-outfit",
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            outfit = data.get('outfit', {})
            
            print_success(f"Outfit API working - {len(outfit)} categories")
            
            # Check each category
            all_have_images = True
            all_have_links = True
            
            for category, items in outfit.items():
                print(f"\n📂 {category}:")
                print(f"   Items: {len(items)}")
                
                if items:
                    item = items[0]
                    print(f"   Example: {item.get('name')}")
                    
                    if not item.get('image_url'):
                        print_error(f"   Missing image_url in {category}")
                        all_have_images = False
                    else:
                        print_success(f"   Has image_url")
                    
                    if not item.get('buy_link'):
                        print_error(f"   Missing buy_link in {category}")
                        all_have_links = False
                    else:
                        print_success(f"   Has buy_link")
            
            return all_have_images and all_have_links
        else:
            print_error(f"API returned status {response.status_code}")
            print_info(f"Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print_error(f"Outfit API failed: {e}")
        return False

def test_image_accessibility():
    """Test 4: Check if image URLs are accessible"""
    print_header("Test 4: Image URL Accessibility")
    
    try:
        # Get a sample item
        response = requests.get(
            f"{API_URL}/api/items/search",
            params={"q": "jacket"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            
            if items and items[0].get('image_url'):
                image_url = items[0]['image_url']
                print_info(f"Testing image URL: {image_url}")
                
                # Try to access the image
                img_response = requests.head(image_url, timeout=5)
                
                if img_response.status_code == 200:
                    print_success("Image URL is accessible")
                    return True
                else:
                    print_error(f"Image URL returned {img_response.status_code}")
                    return False
            else:
                print_error("No items with image_url found")
                return False
        else:
            return False
            
    except Exception as e:
        print_error(f"Image accessibility test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 70)
    print("🧪 Product API Verification Tool")
    print("=" * 70)
    print()
    print("This will test if your API is ready for frontend integration")
    print()
    
    results = []
    
    # Test 1: Health
    results.append(("Backend Health", test_health()))
    
    if not results[0][1]:
        print("\n⚠️  Backend is not running. Cannot continue tests.")
        print_info("Start backend with: uvicorn app.main:app --reload --port 8000")
        return
    
    # Test 2: Search API
    results.append(("Search API", test_search_api()))
    
    # Test 3: Outfit API
    results.append(("Outfit API", test_outfit_api()))
    
    # Test 4: Image URLs
    results.append(("Image URLs", test_image_accessibility()))
    
    # Summary
    print_header("📊 Test Results Summary")
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    print()
    print(f"Total: {passed_count}/{total_count} tests passed")
    print("=" * 70)
    
    if passed_count == total_count:
        print()
        print("🎉 All tests passed! Your API is ready for frontend integration!")
        print()
        print("📝 Next Steps:")
        print("  1. Share API URL with frontend team: http://localhost:8000")
        print("  2. Share API docs: http://localhost:8000/docs")
        print("  3. Frontend can now call: POST /api/items/map-outfit")
        print("  4. All items have image_url and buy_link")
        print()
        print("✅ You're ready to integrate with the frontend!")
    else:
        print()
        print("⚠️  Some tests failed. Please fix the issues above.")
        print()
        if not results[1][1]:  # Search API failed
            print("💡 Tip: Run update_database_links.py to add images and links")
        
    print("=" * 70)

if __name__ == "__main__":
    main()
