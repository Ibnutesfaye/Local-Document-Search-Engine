# Design Document

## Overview

The Local Document Search Engine is a FastAPI-based web application that implements two Information Retrieval algorithms (TF-IDF and BM25) to search through a local collection of text documents. The system follows a modular architecture with clear separation between text preprocessing, search algorithms, evaluation metrics, and the web interface.

## Architecture

The system follows a layered architecture pattern:

```mermaid
graph TB
    A[Web Interface Layer] --> B[Search Logic Layer]
    B --> C[Preprocessing Layer]
    B --> D[Evaluation Layer]
    C --> E[Document Storage Layer]
    D --> E
    
    subgraph "Web Interface Layer"
        A1[FastAPI Routes]
        A2[Jinja2 Templates]
        A3[Static Assets]
    end
    
    subgraph "Search Logic Layer"
        B1[TF-IDF Algorithm]
        B2[BM25 Algorithm]
        B3[Query Processing]
    end
    
    subgraph "Preprocessing Layer"
        C1[Text Normalization]
        C2[Tokenization]
        C3[Stemming]
    end
    
    subgraph "Evaluation Layer"
        D1[Precision Calculation]
        D2[Recall Calculation]
        D3[F1-Score Calculation]
    end
    
    subgraph "Document Storage Layer"
        E1[File System Access]
        E2[Document Indexing]
    end
```

## Components and Interfaces

### 1. Web Interface Component (`app.py`)

**Responsibilities:**
- Handle HTTP requests and responses
- Serve static files and templates
- Coordinate between different system components

**Key Interfaces:**
```python
@app.get("/")
async def search_page() -> HTMLResponse

@app.get("/search")
async def search_documents(query: str, algorithm: str = "tfidf", k: int = 10) -> JSONResponse

@app.get("/evaluate")
async def evaluate_search(queries: List[str], relevance_judgments: Dict) -> JSONResponse
```

### 2. Search Logic Component (`search.py`)

**Responsibilities:**
- Implement TF-IDF and BM25 algorithms
- Handle document indexing and retrieval
- Manage algorithm switching

**Key Classes:**
```python
class DocumentSearcher:
    def __init__(self, documents_path: str)
    def build_index(self) -> None
    def search_tfidf(self, query: str, k: int) -> List[SearchResult]
    def search_bm25(self, query: str, k: int) -> List[SearchResult]
    def get_document_snippet(self, doc_path: str, query: str) -> str

class SearchResult:
    document_name: str
    score: float
    snippet: str
    file_path: str
```

### 3. Preprocessing Component (`preprocessing.py`)

**Responsibilities:**
- Text normalization and cleaning
- Tokenization and stemming
- Stopword removal

**Key Functions:**
```python
def preprocess_text(text: str) -> List[str]
def remove_punctuation(text: str) -> str
def remove_stopwords(tokens: List[str]) -> List[str]
def stem_tokens(tokens: List[str]) -> List[str]
def load_stopwords() -> Set[str]
```

### 4. Evaluation Component (`evaluation.py`)

**Responsibilities:**
- Calculate IR evaluation metrics
- Handle relevance judgments
- Generate evaluation reports

**Key Functions:**
```python
def calculate_precision_at_k(retrieved: List[str], relevant: List[str], k: int) -> float
def calculate_recall_at_k(retrieved: List[str], relevant: List[str], k: int) -> float
def calculate_f1_score(precision: float, recall: float) -> float
def evaluate_queries(searcher: DocumentSearcher, queries: Dict, k_values: List[int]) -> Dict
```

## Data Models

### Document Representation
```python
@dataclass
class Document:
    file_path: str
    content: str
    processed_tokens: List[str]
    
@dataclass
class SearchResult:
    document_name: str
    score: float
    snippet: str
    file_path: str
```

### Query Processing
```python
@dataclass
class Query:
    original_text: str
    processed_tokens: List[str]
    
@dataclass
class SearchRequest:
    query: Query
    algorithm: str  # "tfidf" or "bm25"
    k: int
```

### Evaluation Data
```python
@dataclass
class EvaluationResult:
    query: str
    precision_at_k: Dict[int, float]
    recall_at_k: Dict[int, float]
    f1_at_k: Dict[int, float]
    retrieved_documents: List[str]
```

## Algorithm Implementation Details

### TF-IDF Implementation
- Use scikit-learn's TfidfVectorizer for efficient computation
- Apply cosine similarity for document ranking
- Configure with custom preprocessing pipeline
- Support incremental document addition

### BM25 Implementation  
- Use rank-bm25 library for BM25 scoring
- Configure k1=1.2 and b=0.75 as standard parameters
- Implement custom tokenization integration
- Support dynamic corpus updates

### Text Preprocessing Pipeline
1. **Lowercasing**: Convert all text to lowercase
2. **Punctuation Removal**: Remove all punctuation marks
3. **Tokenization**: Split text into individual words
4. **Stopword Removal**: Remove common English stopwords
5. **Stemming**: Apply Porter stemming algorithm

## Error Handling

### File System Errors
- Handle missing document directories gracefully
- Log file reading errors without crashing
- Provide meaningful error messages to users
- Implement retry mechanisms for transient failures

### Search Errors
- Handle empty query inputs
- Manage cases with no matching documents
- Validate algorithm selection parameters
- Provide fallback responses for malformed requests

### Web Interface Errors
- Implement proper HTTP status codes
- Handle template rendering errors
- Manage static file serving issues
- Provide user-friendly error pages

## Testing Strategy

### Unit Testing
- Test preprocessing functions with various text inputs
- Validate TF-IDF and BM25 scoring accuracy
- Test evaluation metric calculations
- Mock file system operations for consistent testing

### Integration Testing
- Test complete search workflows end-to-end
- Validate API endpoint responses
- Test template rendering with sample data
- Verify algorithm switching functionality

### Performance Testing
- Benchmark search performance with large document collections
- Test memory usage with different corpus sizes
- Validate response times for various query types
- Monitor system resource utilization

## Configuration Management

### Environment Configuration
```python
class Config:
    DOCUMENTS_PATH: str = "data/"
    DEFAULT_ALGORITHM: str = "tfidf"
    DEFAULT_K: int = 10
    MAX_SNIPPET_LENGTH: int = 200
    STOPWORDS_LANGUAGE: str = "english"
```

### Algorithm Parameters
```python
class TFIDFConfig:
    max_features: int = 10000
    ngram_range: Tuple[int, int] = (1, 2)
    
class BM25Config:
    k1: float = 1.2
    b: float = 0.75
```

## Security Considerations

### Input Validation
- Sanitize user query inputs
- Validate file path parameters
- Limit query length and complexity
- Prevent directory traversal attacks

### File Access Control
- Restrict document access to designated directories
- Validate file extensions and types
- Implement safe file reading practices
- Log access attempts for monitoring

## Deployment Architecture

### Local Development
- Use uvicorn for ASGI server
- Enable hot reloading for development
- Configure logging for debugging
- Support environment-specific configurations

### Production Considerations
- Implement proper logging and monitoring
- Configure appropriate security headers
- Optimize for concurrent request handling
- Plan for horizontal scaling if needed