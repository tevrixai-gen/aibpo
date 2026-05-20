from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from app.db.session import get_db
from app.services.routing_service import RoutingService
from app.schemas.auth_schema import ResponseBase
from app.api.v1.routing.schemas import DidLookupRequest, WorkerAssignmentRequest

router = APIRouter(prefix="/routing", tags=["Routing"])

@router.post("/did-lookup", response_model=ResponseBase)
def did_lookup(payload: DidLookupRequest, db: Session = Depends(get_db)):
    """POST /api/v1/routing/did-lookup"""
    try:
        data = RoutingService.did_lookup(db, payload.phone_number)
        return {"success": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/worker-assignment", response_model=ResponseBase)
def worker_assignment(payload: WorkerAssignmentRequest, db: Session = Depends(get_db)):
    """POST /api/v1/routing/worker-assignment"""
    try:
        data = RoutingService.assign_worker(db, payload)
        return {"success": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))
