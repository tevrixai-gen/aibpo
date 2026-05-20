# app/api/v1/escalations/routes.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.escalation_schema import (
    EscalationRuleCreateSchema,
    EscalationTriggerSchema
)
from app.controllers.escalation_controller import EscalationController

router = APIRouter(prefix="/api/v1/escalations", tags=["Escalations"])

@router.get("/rules")
def get_escalation_rules(db: Session = Depends(get_db)):
    return EscalationController.get_rules(db)

@router.post("/rules")
def create_escalation_rule(payload: EscalationRuleCreateSchema, db: Session = Depends(get_db)):
    return EscalationController.create_rule(db, payload)

@router.get("/queues")
def get_escalation_queues(db: Session = Depends(get_db)):
    return EscalationController.get_queues(db)

@router.post("/queues")
def create_escalation_queue(payload: dict, db: Session = Depends(get_db)):
    return EscalationController.create_queue(db, payload)

@router.post("/trigger")
def trigger_escalation(payload: EscalationTriggerSchema, db: Session = Depends(get_db)):
    return EscalationController.trigger(db, payload)