# app/schemas/customer_schema.py

from pydantic import BaseModel, EmailStr
from typing import Optional


class CustomerCreateSchema(BaseModel):
    company_id: int
    first_name: str
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: str
    alternate_phone: Optional[str] = None
    gender: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    source: Optional[str] = None


class CustomerResponseSchema(BaseModel):
    id: int
    company_id: int
    first_name: str
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: str
    city: Optional[str] = None
    state: Optional[str] = None
    is_active: bool

    class Config:
        from_attributes = True