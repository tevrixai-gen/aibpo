# app/services/query_rewriter.py
import logging
from typing import Optional
from app.services.llm_client import call_llm

logger = logging.getLogger(__name__)

class QueryRewriterService:
    """
    FAANG: Improves retrieval quality by normalizing and expanding queries.
    Can use LLM for complex rewriting or rules for simple ones.
    """
    
    @staticmethod
    async def rewrite(query: str, tenant_id: str, context: Optional[str] = None) -> str:
        # Simple expansion if query is too short
        if len(query.split()) < 3:
            expanded = f"{query} detailed explanation and context"
            logger.info(f"Query too short, expanded: {expanded}")
            return expanded
            
        # Optional: Use LLM to rewrite query based on context or intent detection
        # For now, we return as is, but this is the hook for "Google-level" intent detection
        return query

query_rewriter = QueryRewriterService()
