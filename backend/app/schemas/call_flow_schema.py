# app/schemas/call_flow_schema.py

from pydantic import BaseModel
from typing import Optional, Dict, Any

class CallFlowCreateSchema(BaseModel):
    company_id: str
    name: str
    flow_type: str
    description: Optional[str] = None

class CallFlowNodeCreateSchema(BaseModel):
    version_id: str
    node_key: str
    node_type: str
    title: str
    prompt_template: Optional[str] = None
    action_type: str
    metadata_json: Optional[Dict[str, Any]] = {}

class CallFlowEdgeCreateSchema(BaseModel):
    version_id: str
    source_node_id: str
    target_node_id: str
    condition_type: str
    condition_value: str
    priority: int = 1