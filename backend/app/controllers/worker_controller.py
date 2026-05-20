from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from app.services.worker_orchestrator_service import WorkerOrchestratorService

class WorkerController:

    @staticmethod
    async def get_worker_status(db: AsyncSession, worker_id):
        return {"success": True, "data": {"id": worker_id, "status": "active"}}

    @staticmethod
    async def list_active_workers(db: AsyncSession, company_id):
        return {"success": True, "data": []}
