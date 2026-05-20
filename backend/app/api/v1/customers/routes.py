from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.auth_schema import ResponseBase
from app.services.customer_service import CustomerService

router = APIRouter(prefix="/customers", tags=["Customers"])

@router.post("", response_model=ResponseBase)
def create_customer(payload: dict, db: Session = Depends(get_db)):
    """POST /api/v1/customers"""
    customer_service = CustomerService()
    result = customer_service.create_customer(db, payload)
    return {"success": True, "message": "Customer created successfully", "data": {"id": str(result.id)}}
