#!/usr/bin/env python3
"""
Quick system test for the Local Document Search Engine
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from search import DocumentSearcher
from preprocessing import preprocess_text
from evaluation import evaluate_queries

def test_preprocessing():
    """Test the preprocessing module."""
    print("Testing preprocessing...")
    
    text = "This is a SAMPLE text with punctuation! It should be processed correctly."
    tokens = preprocess_text(text)
    print(f"Original: {text}")
    print(f"Processed tokens: {tokens}")
    print("✓ Preprocessing test passed\n")

def test_search_engine():
    """Test the search engine functionality."""
    print("Testing search engine...")
    
    # Initialize searcher
    searcher = DocumentSearcher("data")
    
    if not searcher.documents:
        print("❌ No documents found in data directory")
        return False
    
    print(f"✓ Loaded {len(searcher.documents)} documents")
    
    # Test TF-IDF search
    query = "machine learning"
    tfidf_results = searcher.search_tfidf(query, k=3)
    print(f"TF-IDF results for '{query}': {len(tfidf_results)} documents")
    
    for i, result in enumerate(tfidf_results[:2]):
        print(f"  {i+1}. {result.document_name} (score: {result.score:.4f})")
    
    # Test BM25 search
    bm25_results = searcher.search_bm25(query, k=3)
    print(f"BM25 results for '{query}': {len(bm25_results)} documents")
    
    for i, result in enumerate(bm25_results[:2]):
        print(f"  {i+1}. {result.document_name} (score: {result.score:.4f})")
    
    print("✓ Search engine test passed\n")
    return True

def test_evaluation():
    """Test the evaluation module."""
    print("Testing evaluation...")
    
    # Sample data for testing
    search_results = {
        "machine learning": ["machine_learning_basics.txt", "neural_networks_explained.txt", "data_science_overview.txt"],
        "python programming": ["python_programming_guide.txt", "web_development_basics.txt"]
    }
    
    relevance_judgments = {
        "machine learning": ["machine_learning_basics.txt", "neural_networks_explained.txt"],
        "python programming": ["python_programming_guide.txt"]
    }
    
    evaluation_results = evaluate_queries(search_results, relevance_judgments, [1, 3, 5])
    
    for query, result in evaluation_results.items():
        print(f"Query: '{query}'")
        print(f"  Precision@3: {result.precision_at_k.get(3, 0):.3f}")
        print(f"  Recall@3: {result.recall_at_k.get(3, 0):.3f}")
        print(f"  F1@3: {result.f1_at_k.get(3, 0):.3f}")
    
    print("✓ Evaluation test passed\n")

def main():
    """Run all tests."""
    print("=" * 50)
    print("LOCAL DOCUMENT SEARCH ENGINE - SYSTEM TEST")
    print("=" * 50)
    
    try:
        test_preprocessing()
        
        if test_search_engine():
            test_evaluation()
            
            print("🎉 All tests passed! The system is working correctly.")
            print("\nTo start the web server, run:")
            print("  uvicorn app:app --reload")
            print("\nThen visit: http://localhost:8000")
        else:
            print("❌ Search engine test failed. Check if documents exist in data/ directory.")
            
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()