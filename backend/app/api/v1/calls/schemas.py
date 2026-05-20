from pydantic import BaseModel
from typing import Optional, List, Any, Dict
from uuid import UUID
from datetime import datetime

class ResponseBase(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None

class CallCreate(BaseModel):
    company_id: UUID
    domain_id: UUID
    phone_number: str
    sip_provider_id: UUID
    call_direction: str = "inbound"

class CallStatusUpdate(BaseModel):
    status: str

class CallTranscriptCreate(BaseModel):
    transcript_text: str
    language_code: str = "en"

class CallRecordingCreate(BaseModel):
    recording_url: str
    storage_provider: str = "minio"

class CallCostCreate(BaseModel):
    llm_cost: float = 0.0
    tts_cost: float = 0.0
    stt_cost: float = 0.0
    sip_cost: float = 0.0

class CallSummaryCreate(BaseModel):
    summary: str
    resolution_status: str

class CallSentimentCreate(BaseModel):
    sentiment: str
    score: float

class CallTransferRequest(BaseModel):
    target_queue_id: UUID
    reason: Optional[str] = None
