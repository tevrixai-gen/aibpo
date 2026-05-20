from fastapi import UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.knowledge_repository import KnowledgeRepository
from app.schemas.knowledge_schema import (
    FAQCreateRequest,
    ProductCreateRequest,
    ComplianceRuleCreateRequest,
    EscalationRuleCreateRequest,
)
from app.services.knowledge_service import KnowledgeService
from app.services.embedding_service import EmbeddingService
from app.services.vector_search_service import VectorSearchService


class KnowledgeController:

    @staticmethod
    async def upload_file(
        db: AsyncSession,
        company_id,
        user_id,
        file: UploadFile,
        category: str,
        namespace: str,
        file_type: str
    ):
        knowledge_file = await KnowledgeService.upload_file(
            db=db,
            company_id=company_id,
            user_id=user_id,
            file=file,
            category=category,
            namespace=namespace,
            file_type=file_type
        )

        await db.commit()

        return {
            "success": True,
            "message": "Knowledge file uploaded successfully",
            "data": {
                "id": str(knowledge_file.id),
                "file_name": knowledge_file.file_name,
                "namespace": knowledge_file.namespace,
                "processing_status": knowledge_file.processing_status
            }
        }

    @staticmethod
    async def process_file(
        db: AsyncSession,
        knowledge_file_id
    ):
        knowledge_file = await KnowledgeRepository.get_knowledge_file_by_id(
            db=db,
            knowledge_file_id=knowledge_file_id
        )

        if not knowledge_file:
            raise HTTPException(status_code=404, detail="Knowledge file not found")

        dummy_text = """
        This is sample extracted content from uploaded document.
        This will later be replaced with actual PDF, DOCX, CSV, TXT parsing logic.
        """

        chunks = await EmbeddingService.split_into_chunks(dummy_text)

        for index, chunk_text in enumerate(chunks):
            chunk = await KnowledgeRepository.create_chunk(
                db=db,
                payload={
                    "company_id": knowledge_file.company_id,
                    "knowledge_file_id": knowledge_file.id,
                    "chunk_index": index,
                    "chunk_text": chunk_text,
                    "token_count": len(chunk_text.split()),
                    "namespace": knowledge_file.namespace,
                    "embedding_status": "completed"
                }
            )

            embedding_vector = await EmbeddingService.generate_embedding(chunk_text)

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

        knowledge_file.processing_status = "completed"
        knowledge_file.total_chunks = len(chunks)

        await db.commit()

        return {
            "success": True,
            "message": "Knowledge file processed successfully",
            "data": {
                "knowledge_file_id": str(knowledge_file.id),
                "total_chunks": len(chunks),
                "processing_status": "completed"
            }
        }

    @staticmethod
    async def search_knowledge(
        db: AsyncSession,
        query: str,
        namespace: str,
        top_k: int
    ):
        embedding_vector = await EmbeddingService.generate_embedding(query)

        results = await VectorSearchService.search(
            db=db,
            namespace=namespace,
            embedding_vector=embedding_vector,
            top_k=top_k
        )

        return {
            "success": True,
            "message": "Knowledge search completed",
            "data": [
                {
                    "knowledge_chunk_id": str(row.knowledge_chunk_id),
                    "score": float(row.score),
                    "chunk_text": row.chunk_text
                }
                for row in results
            ]
        }

    @staticmethod
    async def create_faq(
        db: AsyncSession,
        company_id,
        payload: FAQCreateRequest
    ):
        faq = await KnowledgeRepository.create_faq(
            db=db,
            payload={
                "company_id": company_id,
                **payload.model_dump()
            }
        )

        await db.commit()

        return {
            "success": True,
            "message": "FAQ created successfully",
            "data": {
                "id": str(faq.id),
                "question": faq.question
            }
        }

    @staticmethod
    async def create_product(
        db: AsyncSession,
        company_id,
        payload: ProductCreateRequest
    ):
        product = await KnowledgeRepository.create_product(
            db=db,
            payload={
                "company_id": company_id,
                **payload.model_dump()
            }
        )

        await db.commit()

        return {
            "success": True,
            "message": "Product created successfully",
            "data": {
                "id": str(product.id),
                "product_name": product.product_name
            }
        }

    @staticmethod
    async def create_compliance_rule(
        db: AsyncSession,
        company_id,
        payload: ComplianceRuleCreateRequest
    ):
        rule = await KnowledgeRepository.create_compliance_rule(
            db=db,
            payload={
                "company_id": company_id,
                **payload.model_dump()
            }
        )

        await db.commit()

        return {
            "success": True,
            "message": "Compliance rule created successfully",
            "data": {
                "id": str(rule.id),
                "rule_name": rule.rule_name
            }
        }

    @staticmethod
    async def create_escalation_rule(
        db: AsyncSession,
        company_id,
        payload: EscalationRuleCreateRequest
    ):
        rule = await KnowledgeRepository.create_escalation_rule(
            db=db,
            payload={
                "company_id": company_id,
                **payload.model_dump()
            }
        )

        await db.commit()

        return {
            "success": True,
            "message": "Escalation rule created successfully",
            "data": {
                "id": str(rule.id),
                "rule_name": rule.rule_name
            }
        }