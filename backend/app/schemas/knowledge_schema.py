from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel


class KnowledgeFileUploadRequest(BaseModel):
    category: str
    namespace: str
    file_type: str


class KnowledgeSearchRequest(BaseModel):
    query: str
    namespace: str
    top_k: int = 5


class FAQCreateRequest(BaseModel):
    question: str
    answer: str
    category: Optional[str] = None
    language: str = "en"


class ProductCreateRequest(BaseModel):
    product_name: str
    description: Optional[str] = None
    product_code: Optional[str] = None
    category: Optional[str] = None
    pricing_document_url: Optional[str] = None


class ComplianceRuleCreateRequest(BaseModel):
    rule_name: str
    rule_type: str
    rule_text: str
    severity: str = "medium"


class EscalationRuleCreateRequest(BaseModel):
    rule_name: str
    trigger_type: str
    trigger_value: str
    escalation_target: str
    escalation_delay_seconds: int = 0
    notes: Optional[str] = None


class KnowledgeSearchResponse(BaseModel):
    knowledge_chunk_id: UUID
    score: float
    chunk_text: str

class KBStructuredData(BaseModel):
    industry: str
    offerings: List[str]
    target_audience: Optional[str] = None
    eligibility: List[str]
    benefits: List[str]
    rejection_reasons: List[str]

class KBVersionCreate(BaseModel):
    company_id: UUID
    version_name: str
    structured_data: KBStructuredData

class KBProcessingRequest(BaseModel):
    text_data: str