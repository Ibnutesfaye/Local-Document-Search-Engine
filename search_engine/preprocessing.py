"""
Text Preprocessing Module

This module provides text preprocessing utilities for the document search engine.
It implements lowercasing, punctuation removal, stopword removal, and stemming
using NLTK libraries.

Functions:
    preprocess_text(text: str) -> List[str]: Complete preprocessing pipeline
    remove_punctuation(text: str) -> str: Remove punctuation marks
    remove_stopwords(tokens: List[str]) -> List[str]: Filter out stopwords
    stem_tokens(tokens: List[str]) -> List[str]: Apply Porter stemming
    load_stopwords() -> Set[str]: Load NLTK English stopwords
"""

import re
import string
from typing import List, Set
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

# Initialize stemmer and stopwords
stemmer = PorterStemmer()
STOPWORDS = set(stopwords.words('english'))


def load_stopwords() -> Set[str]:
    """
    Load English stopwords from NLTK.
    
    Returns:
        Set[str]: Set of English stopwords
    """
    return STOPWORDS


def remove_punctuation(text: str) -> str:
    """
    Remove punctuation marks from text.
    
    Args:
        text (str): Input text
        
    Returns:
        str: Text with punctuation removed
    """
    # Remove punctuation using string.punctuation
    translator = str.maketrans('', '', string.punctuation)
    return text.translate(translator)


def remove_stopwords(tokens: List[str]) -> List[str]:
    """
    Remove stopwords from a list of tokens.
    
    Args:
        tokens (List[str]): List of word tokens
        
    Returns:
        List[str]: Tokens with stopwords removed
    """
    return [token for token in tokens if token.lower() not in STOPWORDS]


def stem_tokens(tokens: List[str]) -> List[str]:
    """
    Apply Porter stemming to a list of tokens.
    
    Args:
        tokens (List[str]): List of word tokens
        
    Returns:
        List[str]: Stemmed tokens
    """
    return [stemmer.stem(token) for token in tokens]


def preprocess_text(text: str) -> List[str]:
    """
    Complete text preprocessing pipeline.
    
    Applies the following steps:
    1. Convert to lowercase
    2. Remove punctuation
    3. Tokenize into words
    4. Remove stopwords
    5. Apply stemming
    
    Args:
        text (str): Input text to preprocess
        
    Returns:
        List[str]: List of preprocessed tokens
    """
    if not text or not isinstance(text, str):
        return []
    
    # Step 1: Convert to lowercase
    text = text.lower()
    
    # Step 2: Remove punctuation
    text = remove_punctuation(text)
    
    # Step 3: Tokenize into words
    tokens = word_tokenize(text)
    
    # Step 4: Remove stopwords
    tokens = remove_stopwords(tokens)
    
    # Step 5: Apply stemming
    tokens = stem_tokens(tokens)
    
    # Filter out empty tokens
    tokens = [token for token in tokens if token.strip()]
    
    return tokens


def preprocess_query(query: str) -> List[str]:
    """
    Preprocess a search query using the same pipeline as documents.
    
    Args:
        query (str): Search query string
        
    Returns:
        List[str]: Preprocessed query tokens
    """
    return preprocess_text(query)


def preprocess_document(document_text: str) -> List[str]:
    """
    Preprocess a document using the complete preprocessing pipeline.
    
    Args:
        document_text (str): Full document text
        
    Returns:
        List[str]: Preprocessed document tokens
    """
    return preprocess_text(document_text)