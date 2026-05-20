from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel


class AgentCreateRequest(BaseModel):
    agent_name: str
    role: str
    description: Optional[str] = None
    system_prompt: str
    tone: str
    language: str
    working_hours_start: str
    working_hours_end: str
    timezone: str
    transfer_enabled: bool = False
    human_transfer_queue: Optional[str] = None
    allowed_sip_number_id: Optional[UUID] = None


class AgentPromptCreateRequest(BaseModel):
    prompt_name: str
    prompt_text: str


class AgentLanguageCreateRequest(BaseModel):
    language_code: str
    language_name: str
    is_primary: bool = False


class AgentProductsAttachRequest(BaseModel):
    product_ids: List[UUID]


class AgentEscalationsAttachRequest(BaseModel):
    escalation_rule_ids: List[UUID]