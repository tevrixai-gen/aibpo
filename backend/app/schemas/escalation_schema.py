# app/schemas/escalation_schema.py

from pydantic import BaseModel
from typing import Optional

class EscalationRuleCreateSchema(BaseModel):
    company_id: str
    rule_name: str
    trigger_type: str
    trigger_value: str
    priority: int
    escalation_type: str
    queue_id: Optional[str] = None
    fallback_channel: Optional[str] = None

class EscalationTriggerSchema(BaseModel):
    call_id: str
    company_id: str
    trigger_type: str
    trigger_value: str