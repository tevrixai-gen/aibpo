# services/kb_pipeline_service.py

import uuid
import json
import logging
from typing import List, Dict, Any, Optional
from sqlalchemy import text
from app.db.database import AsyncSessionLocal
from app.services.embedding_service import embedding_service
from app.services.kb_service import kb_service
from app.models.kb_version import KBVersionStatus

logger = logging.getLogger(__name__)

class KBPipelineService:
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        Improved chunking with overlap for context preservation.
        """
        words = text.split()
        chunks = []
        if not words:
            return []
            
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            chunks.append(chunk)
            if i + chunk_size >= len(words):
                break
        return chunks

    @staticmethod
    async def process_kb_version(company_id: uuid.UUID, version_id: uuid.UUID, text_data: str, metadata: dict = None):
        """
        Phase 2: Auto Processing Pipeline.
        1. Extract & Clean
        2. Chunk
        3. Embed
        4. Save to Vector Store (linked to version_id)
        """
        async with AsyncSessionLocal() as session:
            try:
                # Update status to processing
                await kb_service.set_status(session, version_id, KBVersionStatus.PROCESSING)
                await session.commit()

                chunks = KBPipelineService.chunk_text(text_data)
                
                for chunk in chunks:
                    embedding = await embedding_service.get_embedding(chunk)
                    
                    await session.execute(
                        text("""
                            INSERT INTO knowledge_base (id, company_id, version_id, content, embedding, metadata_json)
                            VALUES (:id, :company_id, :version_id, :content, :embedding, :metadata)
                        """),
                        {
                            "id": str(uuid.uuid4()),
                            "company_id": str(company_id),
                            "version_id": str(version_id),
                            "content": chunk,
                            "embedding": str(embedding),
                            "metadata": json.dumps(metadata) if metadata else None
                        }
                    )
                
                # Move to testing status
                await kb_service.set_status(session, version_id, KBVersionStatus.TESTING)
                await session.commit()
                logger.info(f"KB Version {version_id} processed successfully.")

            except Exception as e:
                logger.error(f"Failed to process KB Version {version_id}: {e}")
                async with AsyncSessionLocal() as fail_session:
                    await kb_service.set_status(fail_session, version_id, KBVersionStatus.FAILED)
                    await fail_session.commit()
                raise

kb_pipeline_service = KBPipelineService()
