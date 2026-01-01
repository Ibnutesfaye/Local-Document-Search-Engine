"""
FastAPI Application for Local Document Search Engine

This module implements the web interface for the document search engine,
providing REST API endpoints and a web-based search interface.

Endpoints:
    GET /: Search interface page
    GET /search: Search documents API
    GET /evaluate: Evaluate search performance API
"""

import os
import json
from typing import List, Dict, Optional
from pathlib import Path
import logging

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from search import DocumentSearcher, SearchResult
from evaluation import evaluate_queries, calculate_mean_metrics, EvaluationResult

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Local Document Search Engine",
    description="A FastAPI-based search engine using TF-IDF and BM25 algorithms",
    version="1.0.0"
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize Jinja2 templates
templates = Jinja2Templates(directory="templates")

# Initialize document searcher
DOCUMENTS_PATH = "data"
searcher = None

# Sample relevance judgments for evaluation
SAMPLE_RELEVANCE_JUDGMENTS = {
    "machine learning": ["ml_basics.txt", "neural_networks.txt", "deep_learning.txt"],
    "python programming": ["python_tutorial.txt", "programming_guide.txt", "python_basics.txt"],
    "data science": ["data_analysis.txt", "statistics.txt", "data_mining.txt"],
    "artificial intelligence": ["ai_overview.txt", "machine_learning.txt", "neural_networks.txt"]
}


class SearchRequest(BaseModel):
    """Request model for search API."""
    query: str
    algorithm: str = "tfidf"
    k: int = 10


class SearchResponse(BaseModel):
    """Response model for search API."""
    query: str
    algorithm: str
    total_results: int
    results: List[Dict]


class EvaluationRequest(BaseModel):
    """Request model for evaluation API."""
    queries: List[str]
    relevance_judgments: Optional[Dict[str, List[str]]] = None
    algorithm: str = "tfidf"
    k_values: List[int] = [1, 3, 5, 10]


def initialize_searcher():
    """Initialize the document searcher with error handling."""
    global searcher
    try:
        if not Path(DOCUMENTS_PATH).exists():
            logger.warning(f"Documents directory '{DOCUMENTS_PATH}' does not exist. Creating it...")
            Path(DOCUMENTS_PATH).mkdir(exist_ok=True)
        
        searcher = DocumentSearcher(DOCUMENTS_PATH)
        logger.info("Document searcher initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize document searcher: {e}")
        searcher = None


# Initialize searcher on startup
@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup."""
    initialize_searcher()


@app.get("/", response_class=HTMLResponse)
async def search_page(request: Request):
    """
    Serve the main search interface page.
    
    Returns:
        HTMLResponse: Rendered search interface template
    """
    try:
        # Get document count for display
        doc_count = len(searcher.documents) if searcher else 0
        
        return templates.TemplateResponse(
            "index.html", 
            {
                "request": request,
                "doc_count": doc_count,
                "algorithms": ["tfidf", "bm25"]
            }
        )
    except Exception as e:
        logger.error(f"Error serving search page: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/search", response_model=SearchResponse)
async def search_documents(
    query: str = Query(..., description="Search query"),
    algorithm: str = Query("tfidf", description="Search algorithm (tfidf or bm25)"),
    k: int = Query(10, description="Number of results to return", ge=1, le=100)
):
    """
    Search documents using the specified algorithm.
    
    Args:
        query (str): Search query string
        algorithm (str): Algorithm to use ("tfidf" or "bm25")
        k (int): Number of top results to return
        
    Returns:
        SearchResponse: Search results with metadata
    """
    if not searcher:
        raise HTTPException(status_code=503, detail="Search engine not available")
    
    if not query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    algorithm = algorithm.lower()
    if algorithm not in ["tfidf", "bm25"]:
        raise HTTPException(status_code=400, detail="Algorithm must be 'tfidf' or 'bm25'")
    
    try:
        # Perform search
        results = searcher.search(query, algorithm, k)
        
        # Convert results to dict format
        results_dict = []
        for result in results:
            results_dict.append({
                "document_name": result.document_name,
                "score": result.score,
                "snippet": result.snippet,
                "file_path": result.file_path
            })
        
        response = SearchResponse(
            query=query,
            algorithm=algorithm,
            total_results=len(results_dict),
            results=results_dict
        )
        
        logger.info(f"Search completed: query='{query}', algorithm={algorithm}, results={len(results_dict)}")
        return response
        
    except Exception as e:
        logger.error(f"Error during search: {e}")
        raise HTTPException(status_code=500, detail="Search failed")


@app.get("/evaluate")
async def evaluate_search(
    queries: str = Query(..., description="Comma-separated list of queries to evaluate"),
    algorithm: str = Query("tfidf", description="Search algorithm to evaluate"),
    k_values: str = Query("1,3,5,10", description="Comma-separated k values for evaluation")
):
    """
    Evaluate search performance using IR metrics.
    
    Args:
        queries (str): Comma-separated list of queries
        algorithm (str): Algorithm to evaluate ("tfidf" or "bm25")
        k_values (str): Comma-separated k values
        
    Returns:
        JSONResponse: Evaluation results with metrics
    """
    if not searcher:
        raise HTTPException(status_code=503, detail="Search engine not available")
    
    algorithm = algorithm.lower()
    if algorithm not in ["tfidf", "bm25"]:
        raise HTTPException(status_code=400, detail="Algorithm must be 'tfidf' or 'bm25'")
    
    try:
        # Parse input parameters
        query_list = [q.strip() for q in queries.split(",") if q.strip()]
        k_list = [int(k.strip()) for k in k_values.split(",") if k.strip().isdigit()]
        
        if not query_list:
            raise HTTPException(status_code=400, detail="At least one query is required")
        
        if not k_list:
            k_list = [1, 3, 5, 10]
        
        # Perform searches for all queries
        search_results = {}
        for query in query_list:
            results = searcher.search(query, algorithm, max(k_list))
            search_results[query] = [result.document_name for result in results]
        
        # Use sample relevance judgments or create empty ones
        relevance_judgments = {}
        for query in query_list:
            if query in SAMPLE_RELEVANCE_JUDGMENTS:
                relevance_judgments[query] = SAMPLE_RELEVANCE_JUDGMENTS[query]
            else:
                # Create empty relevance judgments for unknown queries
                relevance_judgments[query] = []
                logger.warning(f"No relevance judgments available for query: '{query}'")
        
        # Evaluate queries
        evaluation_results = evaluate_queries(search_results, relevance_judgments, k_list)
        
        # Calculate mean metrics
        mean_metrics = calculate_mean_metrics(evaluation_results, k_list)
        
        # Format response
        response_data = {
            "algorithm": algorithm,
            "queries_evaluated": len(query_list),
            "k_values": k_list,
            "mean_metrics": mean_metrics,
            "individual_results": {}
        }
        
        # Add individual query results
        for query, result in evaluation_results.items():
            response_data["individual_results"][query] = {
                "precision_at_k": result.precision_at_k,
                "recall_at_k": result.recall_at_k,
                "f1_at_k": result.f1_at_k,
                "retrieved_count": len(result.retrieved_documents),
                "relevant_count": len(result.relevant_documents)
            }
        
        logger.info(f"Evaluation completed: {len(query_list)} queries, algorithm={algorithm}")
        return JSONResponse(content=response_data)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid parameter format: {e}")
    except Exception as e:
        logger.error(f"Error during evaluation: {e}")
        raise HTTPException(status_code=500, detail="Evaluation failed")


@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        Dict: Application health status
    """
    return {
        "status": "healthy",
        "searcher_available": searcher is not None,
        "document_count": len(searcher.documents) if searcher else 0
    }


@app.get("/info")
async def get_info():
    """
    Get information about the search engine.
    
    Returns:
        Dict: Search engine information and statistics
    """
    if not searcher:
        return {
            "status": "Search engine not available",
            "document_count": 0,
            "algorithms": ["tfidf", "bm25"]
        }
    
    return {
        "status": "ready",
        "document_count": len(searcher.documents),
        "algorithms": ["tfidf", "bm25"],
        "documents_path": str(searcher.documents_path),
        "sample_queries": list(SAMPLE_RELEVANCE_JUDGMENTS.keys())
    }


# Error handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """Handle 404 errors."""
    return JSONResponse(
        status_code=404,
        content={"detail": "Endpoint not found"}
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)