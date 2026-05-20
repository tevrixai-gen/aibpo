# app/repositories/call_flow_repository.py

from sqlalchemy.orm import Session
from app.models.call_flow import CallFlow
from app.models.call_flow_version import CallFlowVersion
from app.models.call_flow_node import CallFlowNode
from app.models.call_flow_edge import CallFlowEdge

class CallFlowRepository:

    @staticmethod
    def create_flow(db: Session, payload: dict):
        flow = CallFlow(**payload)
        db.add(flow)
        db.commit()
        db.refresh(flow)
        return flow

    @staticmethod
    def create_version(db: Session, payload: dict):
        version = CallFlowVersion(**payload)
        db.add(version)
        db.commit()
        db.refresh(version)
        return version

    @staticmethod
    def create_node(db: Session, payload: dict):
        node = CallFlowNode(**payload)
        db.add(node)
        db.commit()
        db.refresh(node)
        return node

    @staticmethod
    def create_edge(db: Session, payload: dict):
        edge = CallFlowEdge(**payload)
        db.add(edge)
        db.commit()
        db.refresh(edge)
        return edge

    @staticmethod
    def get_flow_by_id(db: Session, flow_id: str):
        return db.query(CallFlow).filter(CallFlow.id == flow_id).first()

    @staticmethod
    def get_active_version(db: Session, flow_id: str):
        return (
            db.query(CallFlowVersion)
            .filter(
                CallFlowVersion.call_flow_id == flow_id,
                CallFlowVersion.status == "published"
            )
            .order_by(CallFlowVersion.version_number.desc())
            .first()
        )

    @staticmethod
    def get_flow_with_nodes(db: Session, flow_id: str):
        flow = db.query(CallFlow).filter(CallFlow.id == flow_id).first()
        if not flow:
            return None
            
        # Include nodes and edges in the response for flow details
        version = CallFlowRepository.get_active_version(db, flow_id)
        nodes = []
        if version:
            nodes = db.query(CallFlowNode).filter(CallFlowNode.version_id == version.id).all()
            
        return {
            "flow_id": str(flow.id),
            "name": flow.name,
            "flow_type": flow.flow_type,
            "active_version_id": str(version.id) if version else None,
            "nodes": [{"node_id": str(n.id), "node_type": n.node_type, "title": n.title} for n in nodes]
        }

    @staticmethod
    def publish_version(db: Session, flow_id: str, version_id: str):
        # Archive current active version
        active = CallFlowRepository.get_active_version(db, flow_id)
        if active:
            active.status = "archived"
            
        # Publish new version
        new_version = db.query(CallFlowVersion).filter(CallFlowVersion.id == version_id).first()
        if new_version:
            new_version.status = "published"
            db.commit()
            return new_version
            
        return None