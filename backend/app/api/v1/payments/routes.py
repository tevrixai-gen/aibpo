# app/api/v1/payments/routes.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db

router = APIRouter(prefix="/payments", tags=["Payments"])

@router.post("/create-link")
async def create_payment_link(payload: dict):
    """POST /api/v1/payments/create-link"""
    call_id = payload.get("call_id")
    amount = payload.get("amount", 0)

    return {
        "success": True,
        "data": {
            "payment_url": f"https://payments.company.com/pay/{call_id}",
            "amount": amount,
            "currency": "INR",
            "expires_in_minutes": 30
        }
    }

@router.post("/verify")
async def verify_payment(payload: dict):
    """POST /api/v1/payments/verify"""
    payment_id = payload.get("payment_id")

    return {
        "success": True,
        "data": {
            "payment_id": payment_id,
            "status": "success",
            "transaction_reference": f"txn_{payment_id}"
        }
    }
