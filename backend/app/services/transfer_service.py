# app/services/transfer_service.py

class TransferService:

    @staticmethod
    async def perform_warm_transfer(
        db,
        call_id: str,
        human_agent_id: str,
        sip_extension: str
    ):
        return {
            "success": True,
            "call_id": call_id,
            "human_agent_id": human_agent_id,
            "sip_extension": sip_extension,
            "transfer_status": "initiated"
        }

    @staticmethod
    async def schedule_callback(
        db,
        payload: dict
    ):
        callback = CallbackRequest(**payload)
        db.add(callback)
        db.commit()
        db.refresh(callback)

        return callback

    @staticmethod
    async def send_whatsapp_fallback(
        db,
        payload: dict
    ):
        whatsapp_log = WhatsAppFallbackLog(**payload)
        db.add(whatsapp_log)
        db.commit()
        db.refresh(whatsapp_log)

        return whatsapp_log

    @staticmethod
    async def send_sms_fallback(
        db,
        payload: dict
    ):
        sms_log = SmsFallbackLog(**payload)
        db.add(sms_log)
        db.commit()
        db.refresh(sms_log)

        return sms_log