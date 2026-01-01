"""
Information Retrieval Evaluation Module

This module provides standard IR evaluation metrics including Precision@k, Recall@k,
and F1-score for evaluating search engine performance.

Functions:
    calculate_precision_at_k: Calculate Precision@k metric
    calculate_recall_at_k: Calculate Recall@k metric
    calculate_f1_score: Calculate F1-score from precision and recall
    evaluate_queries: Evaluate multiple queries with relevance judgments
"""

from typing import List, Dict, Set, Tuple
import logging
from dataclasses import dataclass

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class EvaluationResult:
    """
    Data class for storing evaluation results.
    
    Attributes:
        query (str): The evaluated query
        precision_at_k (Dict[int, float]): Precision@k for different k values
        recall_at_k (Dict[int, float]): Recall@k for different k values
        f1_at_k (Dict[int, float]): F1-score@k for different k values
        retrieved_documents (List[str]): List of retrieved document names
        relevant_documents (List[str]): List of relevant document names
    """
    query: str
    precision_at_k: Dict[int, float]
    recall_at_k: Dict[int, float]
    f1_at_k: Dict[int, float]
    retrieved_documents: List[str]
    relevant_documents: List[str]


def calculate_precision_at_k(retrieved: List[str], relevant: List[str], k: int) -> float:
    """
    Calculate Precision@k metric.
    
    Precision@k = (Number of relevant documents in top-k results) / k
    
    Args:
        retrieved (List[str]): List of retrieved document names in ranked order
        relevant (List[str]): List of relevant document names for the query
        k (int): Number of top results to consider
        
    Returns:
        float: Precision@k value (0.0 to 1.0)
    """
    if k <= 0:
        return 0.0
    
    if not retrieved:
        return 0.0
    
    # Take only top-k results
    top_k_retrieved = retrieved[:k]
    
    # Convert to sets for efficient intersection
    relevant_set = set(relevant)
    top_k_set = set(top_k_retrieved)
    
    # Count relevant documents in top-k
    relevant_in_top_k = len(top_k_set.intersection(relevant_set))
    
    # Calculate precision@k
    precision = relevant_in_top_k / k
    
    return precision


def calculate_recall_at_k(retrieved: List[str], relevant: List[str], k: int) -> float:
    """
    Calculate Recall@k metric.
    
    Recall@k = (Number of relevant documents in top-k results) / (Total relevant documents)
    
    Args:
        retrieved (List[str]): List of retrieved document names in ranked order
        relevant (List[str]): List of relevant document names for the query
        k (int): Number of top results to consider
        
    Returns:
        float: Recall@k value (0.0 to 1.0)
    """
    if not relevant:
        return 0.0
    
    if k <= 0 or not retrieved:
        return 0.0
    
    # Take only top-k results
    top_k_retrieved = retrieved[:k]
    
    # Convert to sets for efficient intersection
    relevant_set = set(relevant)
    top_k_set = set(top_k_retrieved)
    
    # Count relevant documents in top-k
    relevant_in_top_k = len(top_k_set.intersection(relevant_set))
    
    # Calculate recall@k
    recall = relevant_in_top_k / len(relevant_set)
    
    return recall


def calculate_f1_score(precision: float, recall: float) -> float:
    """
    Calculate F1-score from precision and recall.
    
    F1-score = 2 * (precision * recall) / (precision + recall)
    
    Args:
        precision (float): Precision value
        recall (float): Recall value
        
    Returns:
        float: F1-score value (0.0 to 1.0)
    """
    if precision + recall == 0:
        return 0.0
    
    f1 = 2 * (precision * recall) / (precision + recall)
    return f1


def calculate_average_precision(retrieved: List[str], relevant: List[str]) -> float:
    """
    Calculate Average Precision (AP) for a single query.
    
    AP = (1/|relevant|) * Σ(Precision@k * relevance_indicator@k)
    
    Args:
        retrieved (List[str]): List of retrieved document names in ranked order
        relevant (List[str]): List of relevant document names for the query
        
    Returns:
        float: Average Precision value (0.0 to 1.0)
    """
    if not relevant or not retrieved:
        return 0.0
    
    relevant_set = set(relevant)
    precision_sum = 0.0
    relevant_found = 0
    
    for i, doc in enumerate(retrieved):
        if doc in relevant_set:
            relevant_found += 1
            precision_at_i = relevant_found / (i + 1)
            precision_sum += precision_at_i
    
    if relevant_found == 0:
        return 0.0
    
    average_precision = precision_sum / len(relevant_set)
    return average_precision


def evaluate_single_query(
    retrieved: List[str], 
    relevant: List[str], 
    k_values: List[int] = [1, 3, 5, 10]
) -> Tuple[Dict[int, float], Dict[int, float], Dict[int, float]]:
    """
    Evaluate a single query with multiple k values.
    
    Args:
        retrieved (List[str]): List of retrieved document names in ranked order
        relevant (List[str]): List of relevant document names for the query
        k_values (List[int]): List of k values to evaluate
        
    Returns:
        Tuple containing:
            - Dict[int, float]: Precision@k for each k
            - Dict[int, float]: Recall@k for each k  
            - Dict[int, float]: F1-score@k for each k
    """
    precision_at_k = {}
    recall_at_k = {}
    f1_at_k = {}
    
    for k in k_values:
        precision = calculate_precision_at_k(retrieved, relevant, k)
        recall = calculate_recall_at_k(retrieved, relevant, k)
        f1 = calculate_f1_score(precision, recall)
        
        precision_at_k[k] = precision
        recall_at_k[k] = recall
        f1_at_k[k] = f1
    
    return precision_at_k, recall_at_k, f1_at_k


def evaluate_queries(
    search_results: Dict[str, List[str]], 
    relevance_judgments: Dict[str, List[str]], 
    k_values: List[int] = [1, 3, 5, 10]
) -> Dict[str, EvaluationResult]:
    """
    Evaluate multiple queries with relevance judgments.
    
    Args:
        search_results (Dict[str, List[str]]): Query -> list of retrieved document names
        relevance_judgments (Dict[str, List[str]]): Query -> list of relevant document names
        k_values (List[int]): List of k values to evaluate
        
    Returns:
        Dict[str, EvaluationResult]: Query -> evaluation results
    """
    evaluation_results = {}
    
    for query in search_results:
        if query not in relevance_judgments:
            logger.warning(f"No relevance judgments found for query: '{query}'")
            continue
        
        retrieved = search_results[query]
        relevant = relevance_judgments[query]
        
        precision_at_k, recall_at_k, f1_at_k = evaluate_single_query(
            retrieved, relevant, k_values
        )
        
        result = EvaluationResult(
            query=query,
            precision_at_k=precision_at_k,
            recall_at_k=recall_at_k,
            f1_at_k=f1_at_k,
            retrieved_documents=retrieved,
            relevant_documents=relevant
        )
        
        evaluation_results[query] = result
        
        logger.info(f"Evaluated query: '{query}' - P@5: {precision_at_k.get(5, 0):.3f}, "
                   f"R@5: {recall_at_k.get(5, 0):.3f}, F1@5: {f1_at_k.get(5, 0):.3f}")
    
    return evaluation_results


def calculate_mean_metrics(
    evaluation_results: Dict[str, EvaluationResult], 
    k_values: List[int] = [1, 3, 5, 10]
) -> Dict[str, Dict[int, float]]:
    """
    Calculate mean metrics across all queries.
    
    Args:
        evaluation_results (Dict[str, EvaluationResult]): Results from evaluate_queries
        k_values (List[int]): List of k values to calculate means for
        
    Returns:
        Dict[str, Dict[int, float]]: Mean metrics (precision, recall, f1) for each k
    """
    if not evaluation_results:
        return {"precision": {}, "recall": {}, "f1": {}}
    
    mean_precision = {}
    mean_recall = {}
    mean_f1 = {}
    
    for k in k_values:
        precisions = [result.precision_at_k.get(k, 0) for result in evaluation_results.values()]
        recalls = [result.recall_at_k.get(k, 0) for result in evaluation_results.values()]
        f1s = [result.f1_at_k.get(k, 0) for result in evaluation_results.values()]
        
        mean_precision[k] = sum(precisions) / len(precisions) if precisions else 0.0
        mean_recall[k] = sum(recalls) / len(recalls) if recalls else 0.0
        mean_f1[k] = sum(f1s) / len(f1s) if f1s else 0.0
    
    return {
        "precision": mean_precision,
        "recall": mean_recall,
        "f1": mean_f1
    }


def print_evaluation_summary(
    evaluation_results: Dict[str, EvaluationResult], 
    k_values: List[int] = [1, 3, 5, 10]
) -> None:
    """
    Print a formatted summary of evaluation results.
    
    Args:
        evaluation_results (Dict[str, EvaluationResult]): Results from evaluate_queries
        k_values (List[int]): List of k values to include in summary
    """
    if not evaluation_results:
        print("No evaluation results to display.")
        return
    
    print("\n" + "="*80)
    print("EVALUATION SUMMARY")
    print("="*80)
    
    # Individual query results
    for query, result in evaluation_results.items():
        print(f"\nQuery: '{query}'")
        print("-" * 50)
        
        for k in k_values:
            precision = result.precision_at_k.get(k, 0)
            recall = result.recall_at_k.get(k, 0)
            f1 = result.f1_at_k.get(k, 0)
            
            print(f"  @{k:2d}: P={precision:.3f}, R={recall:.3f}, F1={f1:.3f}")
    
    # Mean results
    mean_metrics = calculate_mean_metrics(evaluation_results, k_values)
    
    print(f"\nMEAN RESULTS (across {len(evaluation_results)} queries)")
    print("-" * 50)
    
    for k in k_values:
        precision = mean_metrics["precision"].get(k, 0)
        recall = mean_metrics["recall"].get(k, 0)
        f1 = mean_metrics["f1"].get(k, 0)
        
        print(f"  @{k:2d}: P={precision:.3f}, R={recall:.3f}, F1={f1:.3f}")
    
    print("="*80)