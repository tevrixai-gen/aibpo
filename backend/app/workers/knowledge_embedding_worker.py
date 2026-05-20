from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.knowledge_repository import KnowledgeRepository
from app.services.embedding_service import EmbeddingService
from app.services.llm_client import call_llm

MAX_RETRIES = 3

class KnowledgeEmbeddingWorker:

    @staticmethod
    async def process_file(
        db: AsyncSession,
        knowledge_file,
        extracted_text: str
    ):
        chunks = await EmbeddingService.split_into_chunks(extracted_text)

        for index, chunk_text in enumerate(chunks):
            precomputed_answer = await call_llm(f"Extract key information and answer it clearly based on this chunk:\n{chunk_text}")

            chunk = await KnowledgeRepository.create_chunk(
                db=db,
                payload={
                    "company_id": knowledge_file.company_id,
                    "knowledge_file_id": knowledge_file.id,
                    "chunk_index": index,
                    "chunk_text": chunk_text,
                    "precomputed_answer": precomputed_answer,
                    "token_count": len(chunk_text.split()),
                    "namespace": knowledge_file.namespace,
                    "embedding_status": "processing"
                }
            )

            # Retry logic for embedding generation
            embedding_vector = None
            for retry_count in range(MAX_RETRIES):
                try:
                    embedding_vector = await EmbeddingService.generate_embedding(chunk_text)
                    break
                except Exception as exc:
                    if retry_count == MAX_RETRIES - 1:
                        raise exc

            await KnowledgeRepository.create_embedding(
                db=db,
                payload={
                    "company_id": knowledge_file.company_id,
                    "knowledge_chunk_id": chunk.id,
                    "namespace": knowledge_file.namespace,
                    "embedding_model": "text-embedding-3-small",
                    "vector": embedding_vector
                }
            )

            chunk.embedding_status = "completed"

        knowledge_file.total_chunks = len(chunks)
        knowledge_file.processing_status = "completed"

        await db.commit()