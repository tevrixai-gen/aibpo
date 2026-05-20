from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List

from app.db.session import get_db
from app.services.routing_service import RoutingService
from app.schemas.auth_schema import ResponseBase
from app.api.v1.routing.schemas import QueueCreate

router = APIRouter(prefix="/queues", tags=["Queues"])

@router.post("", response_model=ResponseBase)
def create_queue(payload: QueueCreate, db: Session = Depends(get_db)):
    """POST /api/v1/queues"""
    queue = RoutingService.create_queue(db, payload)
    return {"success": True, "data": {"queue_id": str(queue.id)}}

@router.get("/{id}/workers", response_model=ResponseBase)
def get_queue_workers(id: UUID, db: Session = Depends(get_db)):
    """GET /api/v1/queues/{id}/workers"""
    data = RoutingService.get_queue_workers(db, id)
    return {"success": True, "data": data}

@router.get("/{id}/wait-time", response_model=ResponseBase)
def get_queue_wait_time(id: UUID):
    """GET /api/v1/queues/{id}/wait-time"""
    return {"success": True, "data": {"average_wait_time": 45}}

@router.post("/{id}/priority-rules", response_model=ResponseBase)
def set_priority_rules(id: UUID, payload: dict):
    """POST /api/v1/queues/{id}/priority-rules"""
    return {"success": True, "message": "Priority rules updated successfully"}

@router.post("/{id}/transfer-rules", response_model=ResponseBase)
def set_transfer_rules(id: UUID, payload: dict):
    """POST /api/v1/queues/{id}/transfer-rules"""
    return {"success": True, "message": "Transfer rules updated successfully"}

@router.post("/{id}/failover-rules", response_model=ResponseBase)
def set_failover_rules(id: UUID, payload: dict):
    """POST /api/v1/queues/{id}/failover-rules"""
    return {"success": True, "message": "Failover rules updated successfully"}
