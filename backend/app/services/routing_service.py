from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from uuid import UUID
import logging

from app.models.routing import CallQueue, WorkerAssignment
from app.models.worker_node import WorkerNode
from app.models.did_number_mapping import DIDNumberMapping

logger = logging.getLogger(__name__)

class RoutingService:
    @staticmethod
    def did_lookup(db: Session, phone_number: str) -> Dict[str, Any]:
        mapping = db.query(DidNumberMapping).filter(DidNumberMapping.did_number == phone_number).first()
        if not mapping:
            raise Exception("DID mapping not found")
        return {
            "company_id": str(mapping.company_id),
            "domain_id": str(mapping.domain_id),
            "sip_provider_id": str(mapping.sip_provider_id)
        }

    @staticmethod
    def assign_worker(db: Session, payload: Any) -> Dict[str, Any]:
        # Logic to find best worker node (based on capacity/region)
        worker = db.query(WorkerNode).filter(
            WorkerNode.is_active == True,
            WorkerNode.active_calls < WorkerNode.max_capacity
        ).order_by(WorkerNode.active_calls.asc()).first()
        
        if not worker:
            raise Exception("No available workers")

        return {
            "worker_id": str(worker.id),
            "worker_name": worker.worker_name,
            "queue_name": f"{payload.language_code}-queue" if payload.language_code else "default-queue"
        }

    @staticmethod
    def create_queue(db: Session, payload: Any) -> CallQueue:
        queue = CallQueue(
            queue_name=payload.queue_name,
            domain_id=payload.domain_id,
            language_code=payload.language_code,
            priority=payload.priority
        )
        db.add(queue)
        db.commit()
        db.refresh(queue)
        return queue

    @staticmethod
    def get_queue_workers(db: Session, queue_id: UUID) -> List[Dict[str, Any]]:
        assignments = db.query(WorkerAssignment).filter(WorkerAssignment.queue_id == queue_id).all()
        return [{"worker_id": str(a.worker_id), "is_active": a.is_active} for a in assignments]
# app/services/routing_service.py

class RoutingService:

    @staticmethod
    def get_next_node(db, current_node_id: str, intent: str):
        edge = (
            db.query(CallFlowEdge)
            .filter(
                CallFlowEdge.source_node_id == current_node_id,
                CallFlowEdge.condition_value == intent
            )
            .order_by(CallFlowEdge.priority.asc())
            .first()
        )

        if not edge:
            return None

        return db.query(CallFlowNode).filter(
            CallFlowNode.id == edge.target_node_id
        ).first()