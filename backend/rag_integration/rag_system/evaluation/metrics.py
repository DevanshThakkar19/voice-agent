"""Evaluation metrics and query type definitions."""
from enum import Enum
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime


class QueryType(Enum):
    """Types of queries supported by the system."""
    LOOKUP = "lookup"  # Direct factual queries
    SUMMARIZATION = "summarization"  # Content summarization requests
    SEMANTIC_LINKAGES = "semantic_linkages"  # Relationship and connection queries
    REASONING = "reasoning"  # Multi-step reasoning queries


@dataclass
class EvaluationMetrics:
    """Container for evaluation metrics."""
    query_id: str
    query: str
    query_type: QueryType
    precision: float
    recall: float
    latency_ms: float
    hallucination_rate: float
    retrieved_contexts: int
    relevant_contexts: int
    answer_quality_score: Optional[float] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict:
        """Convert metrics to dictionary."""
        return {
            "query_id": self.query_id,
            "query": self.query,
            "query_type": self.query_type.value,
            "precision": self.precision,
            "recall": self.recall,
            "latency_ms": self.latency_ms,
            "hallucination_rate": self.hallucination_rate,
            "retrieved_contexts": self.retrieved_contexts,
            "relevant_contexts": self.relevant_contexts,
            "answer_quality_score": self.answer_quality_score,
            "timestamp": self.timestamp.isoformat()
        }


class MetricCalculator:
    """Calculate evaluation metrics."""
    
    @staticmethod
    def calculate_precision(retrieved: List[str], relevant: List[str]) -> float:
        """Calculate precision: relevant retrieved / total retrieved."""
        if not retrieved:
            return 0.0
        relevant_retrieved = len(set(retrieved) & set(relevant))
        return relevant_retrieved / len(retrieved)
    
    @staticmethod
    def calculate_recall(retrieved: List[str], relevant: List[str]) -> float:
        """Calculate recall: relevant retrieved / total relevant."""
        if not relevant:
            return 0.0
        relevant_retrieved = len(set(retrieved) & set(relevant))
        return relevant_retrieved / len(relevant)
    
    @staticmethod
    def calculate_f1(precision: float, recall: float) -> float:
        """Calculate F1 score."""
        if precision + recall == 0:
            return 0.0
        return 2 * (precision * recall) / (precision + recall)

