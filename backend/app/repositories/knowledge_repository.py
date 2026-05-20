from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.knowledge_file import KnowledgeFile
from app.models.knowledge_chunk import KnowledgeChunk
from app.models.embedding import Embedding
from app.models.company_faq import CompanyFAQ
from app.models.company_product import CompanyProduct
from app.models.compliance_rule import ComplianceRule
from app.models.escalation_rule import EscalationRule


class KnowledgeRepository:

    @staticmethod
    async def create_knowledge_file(db: AsyncSession, payload: dict):
        knowledge_file = KnowledgeFile(**payload)
        db.add(knowledge_file)
        await db.flush()
        await db.refresh(knowledge_file)
        return knowledge_file

    @staticmethod
    async def create_chunk(db: AsyncSession, payload: dict):
        chunk = KnowledgeChunk(**payload)
        db.add(chunk)
        await db.flush()
        return chunk

    @staticmethod
    async def create_embedding(db: AsyncSession, payload: dict):
        embedding = Embedding(**payload)
        db.add(embedding)
        await db.flush()
        return embedding

    @staticmethod
    async def get_knowledge_file_by_id(db: AsyncSession, knowledge_file_id):
        query = select(KnowledgeFile).where(KnowledgeFile.id == knowledge_file_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def list_company_files(db: AsyncSession, company_id):
        query = (
            select(KnowledgeFile)
            .where(KnowledgeFile.company_id == company_id)
            .order_by(KnowledgeFile.created_at.desc())
        )
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def create_faq(db: AsyncSession, payload: dict):
        faq = CompanyFAQ(**payload)
        db.add(faq)
        await db.flush()
        await db.refresh(faq)
        return faq

    @staticmethod
    async def create_product(db: AsyncSession, payload: dict):
        product = CompanyProduct(**payload)
        db.add(product)
        await db.flush()
        await db.refresh(product)
        return product

    @staticmethod
    async def create_compliance_rule(db: AsyncSession, payload: dict):
        rule = ComplianceRule(**payload)
        db.add(rule)
        await db.flush()
        await db.refresh(rule)
        return rule

    @staticmethod
    async def create_escalation_rule(db: AsyncSession, payload: dict):
        rule = EscalationRule(**payload)
        db.add(rule)
        await db.flush()
        await db.refresh(rule)
        return rule