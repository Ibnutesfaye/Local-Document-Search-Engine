#!/usr/bin/env python3
"""
Demonstration of the Local Document Search Engine
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def demo_search_comparison():
    """Demonstrate TF-IDF vs BM25 comparison."""
    print("🔍 SEARCH ALGORITHM COMPARISON DEMO")
    print("=" * 50)
    
    queries = [
        "machine learning algorithms",
        "python web development",
        "database design principles",
        "artificial intelligence applications"
    ]
    
    for query in queries:
        print(f"\nQuery: '{query}'")
        print("-" * 30)
        
        # TF-IDF Results
        tfidf_response = requests.get(f"{BASE_URL}/search", params={
            "query": query,
            "algorithm": "tfidf",
            "k": 3
        })
        
        # BM25 Results
        bm25_response = requests.get(f"{BASE_URL}/search", params={
            "query": query,
            "algorithm": "bm25", 
            "k": 3
        })
        
        if tfidf_response.status_code == 200 and bm25_response.status_code == 200:
            tfidf_data = tfidf_response.json()
            bm25_data = bm25_response.json()
            
            print("TF-IDF Results:")
            for i, result in enumerate(tfidf_data['results'][:2]):
                print(f"  {i+1}. {result['document_name']} (score: {result['score']:.4f})")
            
            print("BM25 Results:")
            for i, result in enumerate(bm25_data['results'][:2]):
                print(f"  {i+1}. {result['document_name']} (score: {result['score']:.4f})")
        
        time.sleep(0.5)  # Brief pause between queries

def demo_evaluation():
    """Demonstrate evaluation metrics."""
    print("\n📊 EVALUATION METRICS DEMO")
    print("=" * 50)
    
    response = requests.get(f"{BASE_URL}/evaluate", params={
        "queries": "machine learning,python programming,data science",
        "algorithm": "tfidf",
        "k_values": "1,3,5,10"
    })
    
    if response.status_code == 200:
        data = response.json()
        
        print(f"Evaluated {data['queries_evaluated']} queries using {data['algorithm'].upper()}")
        print(f"K values: {data['k_values']}")
        
        print("\nMean Performance Metrics:")
        for metric, values in data['mean_metrics'].items():
            print(f"\n{metric.capitalize()}:")
            for k, value in values.items():
                print(f"  @{k:2}: {value:.3f}")

def demo_system_info():
    """Show system information."""
    print("\n🏗️ SYSTEM INFORMATION")
    print("=" * 50)
    
    # Health check
    health_response = requests.get(f"{BASE_URL}/health")
    if health_response.status_code == 200:
        health_data = health_response.json()
        print(f"Status: {health_data['status']}")
        print(f"Documents loaded: {health_data['document_count']}")
        print(f"Searcher available: {health_data['searcher_available']}")
    
    # System info
    info_response = requests.get(f"{BASE_URL}/info")
    if info_response.status_code == 200:
        info_data = info_response.json()
        print(f"Available algorithms: {', '.join(info_data['algorithms'])}")
        print(f"Sample queries: {', '.join(info_data['sample_queries'])}")

def main():
    """Run the complete demonstration."""
    print("🚀 LOCAL DOCUMENT SEARCH ENGINE DEMONSTRATION")
    print("=" * 60)
    print("Server running at: http://localhost:8000")
    print("Web interface: http://localhost:8000")
    print("API docs: http://localhost:8000/docs")
    
    try:
        demo_system_info()
        demo_search_comparison()
        demo_evaluation()
        
        print("\n" + "=" * 60)
        print("✅ DEMONSTRATION COMPLETE!")
        print("\nKey Features Demonstrated:")
        print("• TF-IDF and BM25 search algorithms")
        print("• Text preprocessing pipeline")
        print("• RESTful API endpoints")
        print("• IR evaluation metrics")
        print("• Real-time search with 8 sample documents")
        
        print("\nNext Steps:")
        print("1. Visit http://localhost:8000 in your browser")
        print("2. Try different search queries")
        print("3. Compare TF-IDF vs BM25 results")
        print("4. Add your own .txt documents to the data/ folder")
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure it's running:")
        print("   uvicorn app:app --reload")
    except Exception as e:
        print(f"❌ Demo failed: {e}")

if __name__ == "__main__":
    main()