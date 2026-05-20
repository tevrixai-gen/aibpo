# services/vector_search_service.py

from typing import List
from sqlalchemy import text
from app.core.database import AsyncSessionLocal
from app.services.embedding_service import embedding_service
from app.core.config import settings

class VectorSearchService:
    """
    FAANG-level Hybrid Search: Combines semantic vector search with keyword-based ranking.
    """
    
    @staticmethod
    async def search(company_id: str, query: str, top_k: int = 10, version_id: str = None) -> List[str]:
        # 1. Get embedding for the query
        query_embedding = await embedding_service.get_embedding(query)

        # 2. Execute hybrid search in Postgres
        async with AsyncSessionLocal() as session:
            # We combine Vector Cosine Distance with Keyword TS_RANK
            # Normalize scores or use a weighted combination
            
            # Version filtering logic
            version_filter = "AND version_id = :version_id" if version_id else ""
            if not version_id:
                # If no version specified, fallback to active_kb_version_id from company
                company_result = await session.execute(
                    text("SELECT active_kb_version_id FROM companies WHERE id = :company_id"),
                    {"company_id": company_id}
                )
                active_version_id = company_result.scalar()
                if active_version_id:
                    version_filter = "AND version_id = :active_version_id"
                    version_id = str(active_version_id)
            
            sql = f"""
                SELECT content,
                       (embedding <=> :embedding) AS vector_score,
                       ts_rank_cd(to_tsvector('english', content), plainto_tsquery('english', :query)) AS keyword_score
                FROM knowledge_base
                WHERE company_id = :company_id {version_filter}
                ORDER BY vector_score ASC, keyword_score DESC
                LIMIT :k
            """
            
            params = {
                "company_id": company_id,
                "embedding": str(query_embedding),
                "query": query,
                "k": top_k
            }
            if version_id:
                params["version_id"] = version_id
                params["active_version_id"] = version_id

            result = await session.execute(text(sql), params)
            
            return [row[0] for row in result.fetchall()]

    @staticmethod
    async def direct_answer(company_id: str, query: str) -> str | None:
        """
        Direct Answer Engine: Bypass LLM if we have a very high confidence match.
        """
        query_embedding = await embedding_service.get_embedding(query)
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                text("""
                    SELECT content,
                           (embedding <=> :embedding) AS vector_score
                    FROM knowledge_base
                    WHERE company_id = :company_id
                    ORDER BY vector_score ASC
                    LIMIT 1
                """),
                {
                    "company_id": company_id,
                    "embedding": str(query_embedding),
                }
            )
            row = result.fetchone()
            if row:
                content, score = row
                # vector_cosine_ops distance: 0 is perfect match.
                # Distance < 0.1 means similarity > 0.9
                if score < 0.1:
                    return content
            return None

# Maintain backward compatibility if needed, but the class is preferred now
async def search_knowledge(company_id: str, query: str, top_k: int = None) -> List[str]:
    return await VectorSearchService.search(company_id, query, top_k or 10)