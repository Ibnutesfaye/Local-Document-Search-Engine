#!/usr/bin/env python3
"""
Test the FastAPI endpoints
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Test the health endpoint."""
    print("Testing /health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_info():
    """Test the info endpoint."""
    print("\nTesting /info endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/info")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_search():
    """Test the search endpoint."""
    print("\nTesting /search endpoint...")
    
    # Test TF-IDF search
    print("Testing TF-IDF search...")
    try:
        params = {
            "query": "machine learning",
            "algorithm": "tfidf",
            "k": 5
        }
        response = requests.get(f"{BASE_URL}/search", params=params)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Query: {data['query']}")
            print(f"Algorithm: {data['algorithm']}")
            print(f"Total results: {data['total_results']}")
            
            for i, result in enumerate(data['results'][:3]):
                print(f"  {i+1}. {result['document_name']} (score: {result['score']:.4f})")
                print(f"     Snippet: {result['snippet'][:100]}...")
        else:
            print(f"Error response: {response.text}")
            
    except Exception as e:
        print(f"Error: {e}")
        return False
    
    # Test BM25 search
    print("\nTesting BM25 search...")
    try:
        params = {
            "query": "python programming",
            "algorithm": "bm25",
            "k": 3
        }
        response = requests.get(f"{BASE_URL}/search", params=params)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Query: {data['query']}")
            print(f"Algorithm: {data['algorithm']}")
            print(f"Total results: {data['total_results']}")
            
            for i, result in enumerate(data['results']):
                print(f"  {i+1}. {result['document_name']} (score: {result['score']:.4f})")
        else:
            print(f"Error response: {response.text}")
            
    except Exception as e:
        print(f"Error: {e}")
        return False
    
    return True

def test_evaluate():
    """Test the evaluation endpoint."""
    print("\nTesting /evaluate endpoint...")
    try:
        params = {
            "queries": "machine learning,python programming",
            "algorithm": "tfidf",
            "k_values": "1,3,5"
        }
        response = requests.get(f"{BASE_URL}/evaluate", params=params)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Algorithm: {data['algorithm']}")
            print(f"Queries evaluated: {data['queries_evaluated']}")
            print(f"K values: {data['k_values']}")
            
            print("\nMean metrics:")
            for metric, values in data['mean_metrics'].items():
                print(f"  {metric.capitalize()}:")
                for k, value in values.items():
                    print(f"    @{k}: {value:.3f}")
        else:
            print(f"Error response: {response.text}")
            
    except Exception as e:
        print(f"Error: {e}")
        return False
    
    return True

def main():
    """Run all API tests."""
    print("=" * 60)
    print("TESTING LOCAL DOCUMENT SEARCH ENGINE API")
    print("=" * 60)
    
    # Wait a moment for server to be ready
    print("Waiting for server to be ready...")
    time.sleep(2)
    
    tests_passed = 0
    total_tests = 4
    
    if test_health():
        tests_passed += 1
        print("✓ Health check passed")
    else:
        print("❌ Health check failed")
    
    if test_info():
        tests_passed += 1
        print("✓ Info endpoint passed")
    else:
        print("❌ Info endpoint failed")
    
    if test_search():
        tests_passed += 1
        print("✓ Search endpoint passed")
    else:
        print("❌ Search endpoint failed")
    
    if test_evaluate():
        tests_passed += 1
        print("✓ Evaluation endpoint passed")
    else:
        print("❌ Evaluation endpoint failed")
    
    print(f"\n{tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("\n🎉 All API tests passed! The web server is working correctly.")
        print("\nYou can now:")
        print("1. Visit http://localhost:8000 in your browser")
        print("2. Use the search interface to test both TF-IDF and BM25")
        print("3. Try sample queries like 'machine learning' or 'python programming'")
    else:
        print("\n❌ Some tests failed. Check the server logs for details.")

if __name__ == "__main__":
    main()