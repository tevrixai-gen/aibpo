# app/controllers/call_flow_controller.py

from fastapi import HTTPException
from app.services.call_flow_service import CallFlowService

class CallFlowController:

    @staticmethod
    def create_flow(db, payload):
        result = CallFlowService.create_flow(db, payload.dict())

        return {
            "success": True,
            "message": "Call flow created successfully",
            "data": {
                "flow_id": str(result["flow"].id),
                "version_id": str(result["version"].id)
            }
        }

    @staticmethod
    def get_flow_details(db, flow_id):
        flow = CallFlowService.get_flow(db, flow_id)
        if not flow:
            raise HTTPException(status_code=404, detail="Flow not found")
            
        return {
            "success": True,
            "data": flow
        }

    @staticmethod
    def create_node(db, flow_id, payload):
        node = CallFlowService.create_node(db, flow_id, payload.dict())
        return {
            "success": True,
            "message": "Node created successfully",
            "data": {
                "node_id": str(node.id),
                "node_type": node.node_type
            }
        }

    @staticmethod
    def create_edge(db, flow_id, payload):
        edge = CallFlowService.create_edge(db, flow_id, payload.dict())
        return {
            "success": True,
            "message": "Edge created successfully",
            "data": {
                "edge_id": str(edge.id)
            }
        }

    @staticmethod
    def publish_flow(db, flow_id, version_id):
        published = CallFlowService.publish_flow(db, flow_id, version_id)

        if not published:
            raise HTTPException(status_code=404, detail="Version not found")

        return {
            "success": True,
            "message": "Flow published successfully"
        }