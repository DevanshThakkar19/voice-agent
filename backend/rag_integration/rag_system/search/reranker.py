"""Topic-based reranking for search results."""
from typing import List, Dict
from loguru import logger


class TopicReranker:
    """Rerank search results based on topic relevance."""
    
    def __init__(self):
        self.topic_keywords = {
            "technology": ["technology", "software", "hardware", "computer", "system", "algorithm"],
            "business": ["business", "company", "revenue", "profit", "market", "customer"],
            "science": ["science", "research", "study", "experiment", "theory", "hypothesis"],
            "education": ["education", "learning", "teaching", "student", "course", "university"]
        }
    
    def rerank_by_topic(
        self,
        results: List[Dict],
        query: str,
        top_n: int = 10
    ) -> List[Dict]:
        """
        Rerank results based on topic relevance.
        
        Args:
            results: List of search results
            query: User query
            top_n: Number of top results to return
        
        Returns:
            Reranked results
        """
        if not results:
            return results
        
        # Detect query topic
        query_topic = self._detect_topic(query)
        
        # Score results by topic relevance
        scored_results = []
        for result in results:
            content = result.get("content", "").lower()
            score = result.get("score", 0.0)
            
            # Boost score if content matches query topic
            topic_boost = self._calculate_topic_relevance(content, query_topic)
            boosted_score = score * (1 + topic_boost * 0.2)  # 20% boost max
            
            # Add domain tag to metadata
            metadata = result.get("metadata", {})
            metadata["domain"] = query_topic
            metadata["topic_relevance_score"] = topic_boost
            
            scored_results.append({
                **result,
                "score": boosted_score,
                "topic_relevance": {
                    "domain": query_topic,
                    "score": topic_boost
                },
                "metadata": metadata
            })
        
        # Sort by boosted score
        reranked = sorted(scored_results, key=lambda x: x["score"], reverse=True)
        
        logger.info(f"Reranked {len(results)} results by topic '{query_topic}'")
        return reranked[:top_n]
    
    def _detect_topic(self, query: str) -> str:
        """Detect the topic of a query."""
        query_lower = query.lower()
        
        topic_scores = {}
        for topic, keywords in self.topic_keywords.items():
            score = sum(1 for keyword in keywords if keyword in query_lower)
            if score > 0:
                topic_scores[topic] = score
        
        if topic_scores:
            return max(topic_scores, key=topic_scores.get)
        return "general"
    
    def _calculate_topic_relevance(self, content: str, topic: str) -> float:
        """Calculate how relevant content is to a topic."""
        if topic == "general":
            return 0.0
        
        keywords = self.topic_keywords.get(topic, [])
        if not keywords:
            return 0.0
        
        matches = sum(1 for keyword in keywords if keyword in content)
        # Normalize to 0-1 range
        relevance = min(matches / len(keywords), 1.0)
        return relevance


