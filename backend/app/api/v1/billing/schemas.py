from pydantic import BaseModel, EmailStr
from typing import Optional, List, Any
from uuid import UUID

class ResponseBase(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None

class PaymentRequest(BaseModel):
    amount: float
    currency: str = "USD"
    payment_method_id: str

class BillingSummary(BaseModel):
    current_balance: float
    total_spent: float
    last_invoice_amount: float
    status: str

class UsageSummary(BaseModel):
    calls_count: int
    minutes_used: float
    llm_tokens: int
    cost_estimate: float
