# app/services/reranker.py
from typing import List
import logging

logger = logging.getLogger(__name__)

class RerankerService:
    """
    FAANG: Quality boost layer. Re-evaluates retrieved documents against the query.
    Initial version: Simple overlap/set scoring.
    Upgrade path: Cross-encoder or LLM-based reranking.
    """
    
    @staticmethod
    async def rerank(query: str, documents: List[str], top_k: int = 3) -> List[str]:
        if not documents:
            return []
            
        scored = []
        query_set = set(query.lower().split())
        
        for doc in documents:
            doc_set = set(doc.lower().split())
            # Simple keyword overlap score
            score = len(query_set & doc_set)
            scored.append((score, doc))
            
        # Sort by score descending
        scored.sort(key=lambda x: x[0], reverse=True)
        
        selected = [doc for _, doc in scored[:top_k]]
        logger.info(f"Reranked {len(documents)} docs down to {len(selected)}")
        return selected

reranker = RerankerService()
