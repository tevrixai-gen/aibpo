# app/services/sip_transfer_service.py

class SIPTransferService:

    @staticmethod
    async def initiate_transfer(
        call_id: str,
        target_extension: str,
        transfer_mode: str = "warm_transfer"
    ):
        return {
            "success": True,
            "call_id": call_id,
            "target_extension": target_extension,
            "transfer_mode": transfer_mode,
            "sip_status": "initiated"
        }