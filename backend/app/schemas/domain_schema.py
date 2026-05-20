# schemas/domain_schema.py

from typing import List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

class DomainCreate(BaseModel):
    id: str = Field(..., min_length=2, max_length=50)
    name: str = Field(..., min_length=2, max_length=255)
    description: Optional[str] = None

class DomainResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    is_active: bool

class DomainAgentCreate(BaseModel):
    domain_id: str
    name: str
    version: str = "v1"
    base_prompt: str
    default_tone: Optional[str] = "professional"
    default_language: str = "en"
    rules: Optional[List[str]] = None
    compliance: Optional[List[str]] = None
    products: Optional[List[str]] = None

class DomainAgentResponse(BaseModel):
    id: UUID
    domain_id: str
    name: str
    version: str
    is_active: bool

class CompanyDomainSelect(BaseModel):
    domain_id: str

class CompanyDomainConfigUpdate(BaseModel):
    tone: Optional[str] = None
    language: Optional[str] = None
    sales_style: Optional[str] = None
    compliance_mode: Optional[str] = None
    custom_prompt: Optional[str] = None
    extra_rules: Optional[List[str]] = None

class CompanyDomainRuntimeConfig(BaseModel):
    domain: str
    agent_id: UUID
    final_prompt: str
    tone: str
    language: str
    rules: List[str]
    compliance: List[str]
    products: List[str]
