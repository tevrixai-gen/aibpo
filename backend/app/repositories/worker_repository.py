from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.worker_node import WorkerNode

class WorkerRepository:

    @staticmethod
    async def create(db: AsyncSession, payload: dict):
        worker = WorkerNode(**payload)
        db.add(worker)
        await db.flush()
        return worker

    @staticmethod
    async def get_by_id(db: AsyncSession, worker_id: str):
        query = select(WorkerNode).where(WorkerNode.id == worker_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()
