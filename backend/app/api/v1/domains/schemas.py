from pydantic import BaseModel, ConfigDict
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime

class ResponseBase(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None

# --- Domain Base Schemas ---

class DomainCreate(BaseModel):
    domain_name: str
    display_name: str
    description: Optional[str] = None

class DomainResponse(BaseModel):
    id: UUID
    domain_name: str
    display_name: str
    description: Optional[str] = None
    is_active: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# --- Template Schemas ---

class PromptTemplateCreate(BaseModel):
    template_name: str
    prompt_text: str
    language_code: str = "en"
    version: int = 1

class FAQTemplateCreate(BaseModel):
    question: str
    answer: str
    language_code: str = "en"

class RuleTemplateCreate(BaseModel):
    rule_name: str
    rule_value: str

class ProductTemplateCreate(BaseModel):
    product_name: str
    description: Optional[str] = None

class EscalationTemplateCreate(BaseModel):
    escalation_type: str
    target_queue: str

# --- Assignment & Override Schemas ---

class DomainAssignment(BaseModel):
    domain_id: UUID
    is_primary: bool = False

class DomainOverrideUpdate(BaseModel):
    custom_prompt: Optional[str] = None
    custom_llm_model: Optional[str] = None
    custom_voice_provider: Optional[str] = None
    custom_voice_id: Optional[str] = None
    custom_rules: Optional[Dict[str, Any]] = None
    custom_products: Optional[Dict[str, Any]] = None
    custom_faqs: Optional[Dict[str, Any]] = None
