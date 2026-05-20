# app/services/call_flow_service.py

from app.repositories.call_flow_repository import CallFlowRepository

class CallFlowService:

    @staticmethod
    def create_flow(db, payload):
        flow = CallFlowRepository.create_flow(db, payload)

        version = CallFlowRepository.create_version(db, {
            "call_flow_id": str(flow.id),
            "version_number": 1,
            "status": "draft"
        })

        return {
            "flow": flow,
            "version": version
        }

    @staticmethod
    def get_flow(db, flow_id: str):
        return CallFlowRepository.get_flow_with_nodes(db, flow_id)

    @staticmethod
    def create_node(db, flow_id: str, payload: dict):
        # Ensure flow exists
        return CallFlowRepository.create_node(db, payload)

    @staticmethod
    def create_edge(db, flow_id: str, payload: dict):
        return CallFlowRepository.create_edge(db, payload)

    @staticmethod
    def publish_flow(db, flow_id: str, version_id: str):
        return CallFlowRepository.publish_version(db, flow_id, version_id)