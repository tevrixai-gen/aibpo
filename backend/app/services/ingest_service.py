# services/ingest_service.py

import uuid
from typing import List
from sqlalchemy import text
from app.core.database import AsyncSessionLocal
from app.services.embedding_service import embedding_service

def chunk_text(text: str, chunk_size: int = 200) -> List[str]:
    """Simple word-based chunking."""
    words = text.split()
    return [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]

async def ingest_document(company_id: str, text_data: str, metadata: dict = None):
    """
    FAANG: Production-grade ingestion pipeline.
    Chunks text, generates embeddings, and saves to pgvector.
    """
    chunks = chunk_text(text_data)
    
    async with AsyncSessionLocal() as session:
        for chunk in chunks:
            embedding = await embedding_service.get_embedding(chunk)
            
            await session.execute(
                text("""
                    INSERT INTO knowledge_base (id, company_id, content, embedding, metadata_json)
                    VALUES (:id, :company_id, :content, :embedding, :metadata)
                """),
                {
                    "id": str(uuid.uuid4()),
                    "company_id": company_id,
                    "content": chunk,
                    "embedding": str(embedding),
                    "metadata": json.dumps(metadata) if metadata else None
                }
            )
        
        await session.commit()
