from pydantic import BaseModel
from typing import Optional, List, Any, Dict
from uuid import UUID

class ResponseBase(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None

class CallAnalyticsResponse(BaseModel):
    total_calls: int
    avg_call_duration: float
    avg_cost: float
    success_rate: float

class ProviderHealthStatus(BaseModel):
    provider_name: str
    status: str
    latency_ms: int

class AnalyticsSummary(BaseModel):
    total_calls: int
    total_minutes: int
    total_llm_tokens: int
    cost_breakdown: Optional[Dict[str, float]] = None
