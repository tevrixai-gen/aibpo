from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List

from app.db.session import get_db
from app.services.worker_service import WorkerService
from app.schemas.auth_schema import ResponseBase
from app.api.v1.workers.schemas import WorkerCreate, WorkerResponse

router = APIRouter(prefix="/workers", tags=["Workers"])

# --- Internal Worker Management ---

@router.post("/register", response_model=ResponseBase)
def register_worker(payload: dict, db: Session = Depends(get_db)):
    """POST /api/v1/workers/register - Register a new worker node"""
    worker = WorkerService.register_worker(db, payload)
    return {
        "success": True,
        "message": "Worker registered successfully",
        "data": {"worker_id": str(worker.id)}
    }

@router.post("/heartbeat", response_model=ResponseBase)
def worker_heartbeat(payload: dict, db: Session = Depends(get_db)):
    """POST /api/v1/workers/heartbeat - Update worker health status"""
    result = WorkerService.heartbeat(db, payload)
    if not result:
        raise HTTPException(status_code=404, detail="Worker not found")
    return {"success": True, "message": "Worker heartbeat updated"}

@router.get("/metrics", response_model=ResponseBase)
def get_all_worker_metrics(db: Session = Depends(get_db)):
    """GET /api/v1/workers/metrics - List all workers with health stats"""
    data = WorkerService.get_worker_metrics(db)
    return {"success": True, "data": data}

@router.post("/unhealthy", response_model=ResponseBase)
def mark_worker_unhealthy(payload: dict, db: Session = Depends(get_db)):
    """POST /api/v1/workers/unhealthy - Manually mark a worker as unhealthy"""
    worker = WorkerService.mark_worker_unhealthy(db, payload["worker_id"])
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    return {
        "success": True,
        "message": "Worker marked as unhealthy",
        "data": {
            "worker_id": str(worker.id),
            "health_status": worker.health_status
        }
    }

@router.post("/failures", response_model=ResponseBase)
def log_worker_failure(payload: dict, db: Session = Depends(get_db)):
    """POST /api/v1/workers/failures - Log a worker failure"""
    failure = WorkerService.get_worker_failures(db, payload)
    return {
        "success": True,
        "message": "Worker failure logged successfully",
        "data": {"failure_id": str(failure.id)}
    }

# --- Per-Worker Endpoints ---

@router.post("", response_model=ResponseBase)
def create_worker(payload: WorkerCreate, db: Session = Depends(get_db)):
    """POST /api/v1/workers"""
    worker = WorkerService.create_worker(db, payload)
    return {"success": True, "data": {"worker_id": str(worker.id)}}

@router.get("/{id}/health", response_model=ResponseBase)
def get_worker_health(id: UUID, db: Session = Depends(get_db)):
    """GET /api/v1/workers/{id}/health"""
    try:
        data = WorkerService.get_worker_health(db, id)
        return {"success": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/{id}/capacity", response_model=ResponseBase)
def get_worker_capacity(id: UUID, db: Session = Depends(get_db)):
    """GET /api/v1/workers/{id}/capacity"""
    try:
        data = WorkerService.get_worker_capacity(db, id)
        return {"success": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/{id}/assignments", response_model=ResponseBase)
def get_worker_assignments(id: UUID, db: Session = Depends(get_db)):
    """GET /api/v1/workers/{id}/assignments"""
    data = WorkerService.get_worker_assignments(db, id)
    return {"success": True, "data": data}
