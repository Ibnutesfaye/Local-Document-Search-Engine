"""
Document Search Module

This module implements document search functionality using TF-IDF and BM25 algorithms.
It provides a unified interface for searching through a collection of text documents.

Classes:
    SearchResult: Data class for search results
    DocumentSearcher: Main search engine class
"""

import os
import re
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
from pathlib import Path
import logging

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from rank_bm25 import BM25Okapi
import numpy as np

from preprocessing import preprocess_text, preprocess_query

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """
    Data class representing a search result.
    
    Attributes:
        document_name (str): Name of the document file
        score (float): Relevance score
        snippet (str): Text snippet from the document
        file_path (str): Full path to the document file
    """
    document_name: str
    score: float
    snippet: str
    file_path: str


class DocumentSearcher:
    """
    Main document search engine class.
    
    Supports both TF-IDF and BM25 ranking algorithms for document retrieval.
    """
    
    def __init__(self, documents_path: str):
        """
        Initialize the document searcher.
        
        Args:
            documents_path (str): Path to directory containing text documents
        """
        self.documents_path = Path(documents_path)
        self.documents: Dict[str, str] = {}  # filename -> content
        self.processed_documents: Dict[str, List[str]] = {}  # filename -> tokens
        self.document_list: List[str] = []  # ordered list of filenames
        
        # TF-IDF components
        self.tfidf_vectorizer: Optional[TfidfVectorizer] = None
        self.tfidf_matrix = None
        
        # BM25 components
        self.bm25: Optional[BM25Okapi] = None
        
        # Load and index documents
        self.build_index()
    
    def load_documents(self) -> None:
        """
        Load all .txt documents from the documents directory.
        """
        if not self.documents_path.exists():
            logger.error(f"Documents directory does not exist: {self.documents_path}")
            return
        
        txt_files = list(self.documents_path.glob("*.txt"))
        
        if not txt_files:
            logger.warning(f"No .txt files found in {self.documents_path}")
            return
        
        logger.info(f"Loading {len(txt_files)} documents...")
        
        for file_path in txt_files:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    if content.strip():  # Only add non-empty documents
                        self.documents[file_path.name] = content
                        self.document_list.append(file_path.name)
                        logger.debug(f"Loaded document: {file_path.name}")
            except Exception as e:
                logger.error(f"Error loading document {file_path}: {e}")
        
        logger.info(f"Successfully loaded {len(self.documents)} documents")
    
    def preprocess_documents(self) -> None:
        """
        Preprocess all loaded documents using the preprocessing pipeline.
        """
        logger.info("Preprocessing documents...")
        
        for filename, content in self.documents.items():
            try:
                processed_tokens = preprocess_text(content)
                self.processed_documents[filename] = processed_tokens
                logger.debug(f"Preprocessed document: {filename} ({len(processed_tokens)} tokens)")
            except Exception as e:
                logger.error(f"Error preprocessing document {filename}: {e}")
                self.processed_documents[filename] = []
        
        logger.info(f"Preprocessed {len(self.processed_documents)} documents")
    
    def build_index(self) -> None:
        """
        Build search indices for both TF-IDF and BM25 algorithms.
        """
        logger.info("Building search index...")
        
        # Load and preprocess documents
        self.load_documents()
        
        if not self.documents:
            logger.warning("No documents loaded. Search functionality will be limited.")
            return
        
        self.preprocess_documents()
        
        # Build TF-IDF index
        self._build_tfidf_index()
        
        # Build BM25 index
        self._build_bm25_index()
        
        logger.info("Search index built successfully")
    
    def _build_tfidf_index(self) -> None:
        """
        Build TF-IDF vectorizer and document matrix.
        """
        try:
            # Create corpus of preprocessed documents (joined as strings)
            corpus = []
            for filename in self.document_list:
                tokens = self.processed_documents.get(filename, [])
                corpus.append(' '.join(tokens))
            
            # Initialize and fit TF-IDF vectorizer
            self.tfidf_vectorizer = TfidfVectorizer(
                lowercase=False,  # Already preprocessed
                token_pattern=r'\b\w+\b',  # Simple word pattern
                max_features=10000,
                ngram_range=(1, 2)  # Unigrams and bigrams
            )
            
            self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(corpus)
            logger.info(f"TF-IDF index built: {self.tfidf_matrix.shape}")
            
        except Exception as e:
            logger.error(f"Error building TF-IDF index: {e}")
            self.tfidf_vectorizer = None
            self.tfidf_matrix = None
    
    def _build_bm25_index(self) -> None:
        """
        Build BM25 index from preprocessed documents.
        """
        try:
            # Create corpus of token lists for BM25
            corpus = []
            for filename in self.document_list:
                tokens = self.processed_documents.get(filename, [])
                corpus.append(tokens)
            
            # Initialize BM25 with default parameters (k1=1.2, b=0.75)
            self.bm25 = BM25Okapi(corpus)
            logger.info(f"BM25 index built for {len(corpus)} documents")
            
        except Exception as e:
            logger.error(f"Error building BM25 index: {e}")
            self.bm25 = None
    
    def get_document_snippet(self, filename: str, query: str, max_length: int = 200) -> str:
        """
        Extract a relevant snippet from a document based on the query.
        
        Args:
            filename (str): Name of the document file
            query (str): Search query
            max_length (int): Maximum snippet length
            
        Returns:
            str: Document snippet containing query terms
        """
        if filename not in self.documents:
            return ""
        
        content = self.documents[filename]
        query_terms = preprocess_query(query)
        
        if not query_terms:
            # Return beginning of document if no query terms
            return content[:max_length] + "..." if len(content) > max_length else content
        
        # Find the best sentence containing query terms
        sentences = re.split(r'[.!?]+', content)
        best_sentence = ""
        max_matches = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # Count query term matches in this sentence
            sentence_lower = sentence.lower()
            matches = sum(1 for term in query_terms if term in sentence_lower)
            
            if matches > max_matches:
                max_matches = matches
                best_sentence = sentence
        
        # If no matches found, return beginning of document
        if not best_sentence:
            best_sentence = content[:max_length]
        
        # Truncate if too long
        if len(best_sentence) > max_length:
            best_sentence = best_sentence[:max_length] + "..."
        
        return best_sentence
    
    def search_tfidf(self, query: str, k: int = 10) -> List[SearchResult]:
        """
        Search documents using TF-IDF and cosine similarity.
        
        Args:
            query (str): Search query
            k (int): Number of top results to return
            
        Returns:
            List[SearchResult]: Ranked search results
        """
        if not self.tfidf_vectorizer or self.tfidf_matrix is None:
            logger.error("TF-IDF index not available")
            return []
        
        if not query.strip():
            return []
        
        try:
            # Preprocess query and join tokens
            query_tokens = preprocess_query(query)
            processed_query = ' '.join(query_tokens)
            
            if not processed_query:
                return []
            
            # Transform query using fitted vectorizer
            query_vector = self.tfidf_vectorizer.transform([processed_query])
            
            # Calculate cosine similarity
            similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
            
            # Get top k results
            top_indices = np.argsort(similarities)[::-1][:k]
            
            results = []
            for idx in top_indices:
                if similarities[idx] > 0:  # Only include documents with positive similarity
                    filename = self.document_list[idx]
                    snippet = self.get_document_snippet(filename, query)
                    file_path = str(self.documents_path / filename)
                    
                    result = SearchResult(
                        document_name=filename,
                        score=float(similarities[idx]),
                        snippet=snippet,
                        file_path=file_path
                    )
                    results.append(result)
            
            logger.info(f"TF-IDF search returned {len(results)} results for query: '{query}'")
            return results
            
        except Exception as e:
            logger.error(f"Error in TF-IDF search: {e}")
            return []
    
    def search_bm25(self, query: str, k: int = 10) -> List[SearchResult]:
        """
        Search documents using BM25 algorithm.
        
        Args:
            query (str): Search query
            k (int): Number of top results to return
            
        Returns:
            List[SearchResult]: Ranked search results
        """
        if not self.bm25:
            logger.error("BM25 index not available")
            return []
        
        if not query.strip():
            return []
        
        try:
            # Preprocess query
            query_tokens = preprocess_query(query)
            
            if not query_tokens:
                return []
            
            # Get BM25 scores
            scores = self.bm25.get_scores(query_tokens)
            
            # Get top k results
            top_indices = np.argsort(scores)[::-1][:k]
            
            results = []
            for idx in top_indices:
                if scores[idx] > 0:  # Only include documents with positive scores
                    filename = self.document_list[idx]
                    snippet = self.get_document_snippet(filename, query)
                    file_path = str(self.documents_path / filename)
                    
                    result = SearchResult(
                        document_name=filename,
                        score=float(scores[idx]),
                        snippet=snippet,
                        file_path=file_path
                    )
                    results.append(result)
            
            logger.info(f"BM25 search returned {len(results)} results for query: '{query}'")
            return results
            
        except Exception as e:
            logger.error(f"Error in BM25 search: {e}")
            return []
    
    def search(self, query: str, algorithm: str = "tfidf", k: int = 10) -> List[SearchResult]:
        """
        Search documents using the specified algorithm.
        
        Args:
            query (str): Search query
            algorithm (str): Algorithm to use ("tfidf" or "bm25")
            k (int): Number of top results to return
            
        Returns:
            List[SearchResult]: Ranked search results
        """
        algorithm = algorithm.lower()
        
        if algorithm == "tfidf":
            return self.search_tfidf(query, k)
        elif algorithm == "bm25":
            return self.search_bm25(query, k)
        else:
            logger.error(f"Unknown algorithm: {algorithm}")
            return []