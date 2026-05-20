from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.domain import Domain


class DomainRepository:

    @staticmethod
    async def create(db: AsyncSession, payload: dict):
        domain = Domain(**payload)
        db.add(domain)
        await db.commit()
        await db.refresh(domain)
        return domain

    @staticmethod
    async def get_by_name(db: AsyncSession, domain_name: str):
        query = select(Domain).where(Domain.domain_name == domain_name)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def list_all(db: AsyncSession):
        query = select(Domain).order_by(Domain.created_at.desc())
        result = await db.execute(query)
        return result.scalars().all()