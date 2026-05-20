# app/api/v1/call_flows/routes.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.call_flow_schema import (
    CallFlowCreateSchema,
    CallFlowNodeCreateSchema,
    CallFlowEdgeCreateSchema
)
from app.controllers.call_flow_controller import CallFlowController

router = APIRouter(prefix="/api/v1/call-flows", tags=["Call Flows"])

@router.post("")
def create_call_flow(payload: CallFlowCreateSchema, db: Session = Depends(get_db)):
    return CallFlowController.create_flow(db, payload)

@router.get("/{flow_id}")
def get_call_flow(flow_id: str, db: Session = Depends(get_db)):
    return CallFlowController.get_flow_details(db, flow_id)

@router.post("/{flow_id}/nodes")
def create_call_flow_node(flow_id: str, payload: CallFlowNodeCreateSchema, db: Session = Depends(get_db)):
    return CallFlowController.create_node(db, flow_id, payload)

@router.post("/{flow_id}/edges")
def create_call_flow_edge(flow_id: str, payload: CallFlowEdgeCreateSchema, db: Session = Depends(get_db)):
    return CallFlowController.create_edge(db, flow_id, payload)

@router.post("/{flow_id}/publish")
def publish_call_flow(flow_id: str, payload: dict, db: Session = Depends(get_db)):
    return CallFlowController.publish_flow(
        db=db,
        flow_id=flow_id,
        version_id=payload["version_id"]
    )