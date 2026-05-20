# app/api/v1/transfers/routes.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4

from app.db.session import get_db
from app.models.callback_request import CallbackRequest
from app.models.whatsapp_fallback_log import WhatsAppFallbackLog
from app.models.sms_fallback_log import SmsFallbackLog
from app.models.transfer_log import TransferLog

router = APIRouter(prefix="/transfers", tags=["Transfers"])

@router.post("/warm-transfer")
def warm_transfer(payload: dict, db: Session = Depends(get_db)):
    """POST /api/v1/transfers/warm-transfer"""
    log = TransferLog(
        call_id=payload["call_id"],
        transfer_type="warm_transfer",
        source_agent_type="ai",
        target_agent_id=payload.get("human_agent_id"),
        transfer_status="initiated",
        transfer_reason="warm_transfer_requested"
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    return {
        "success": True,
        "data": {
            "call_id": payload["call_id"],
            "transfer_status": "initiated",
            "sip_extension": payload.get("sip_extension", "")
        }
    }

@router.post("/callback")
def schedule_callback(payload: dict, db: Session = Depends(get_db)):
    """POST /api/v1/transfers/callback"""
    callback = CallbackRequest(
        company_id=payload["company_id"],
        customer_id=payload.get("customer_id"),
        call_id=payload.get("call_id"),
        phone_number=payload["phone_number"],
        callback_reason=payload.get("callback_reason", ""),
        scheduled_at=payload.get("scheduled_at"),
        status="pending"
    )
    db.add(callback)
    db.commit()
    db.refresh(callback)

    return {
        "success": True,
        "message": "Callback scheduled successfully",
        "data": {
            "callback_id": str(callback.id),
            "callback_status": "pending"
        }
    }

@router.post("/whatsapp-fallback")
def whatsapp_fallback(payload: dict, db: Session = Depends(get_db)):
    """POST /api/v1/transfers/whatsapp-fallback"""
    log = WhatsAppFallbackLog(
        company_id=payload["company_id"],
        customer_id=payload.get("customer_id"),
        call_id=payload.get("call_id"),
        phone_number=payload["phone_number"],
        message_template=payload.get("message_template", ""),
        delivery_status="pending"
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    return {
        "success": True,
        "message": "WhatsApp fallback sent successfully",
        "data": {
            "fallback_id": str(log.id),
            "delivery_status": "pending"
        }
    }

@router.post("/sms-fallback")
def sms_fallback(payload: dict, db: Session = Depends(get_db)):
    """POST /api/v1/transfers/sms-fallback"""
    log = SmsFallbackLog(
        company_id=payload["company_id"],
        customer_id=payload.get("customer_id"),
        call_id=payload.get("call_id"),
        phone_number=payload["phone_number"],
        message_body=payload.get("message_body", ""),
        delivery_status="pending"
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    return {
        "success": True,
        "message": "SMS fallback sent successfully",
        "data": {
            "sms_log_id": str(log.id),
            "delivery_status": "pending"
        }
    }
