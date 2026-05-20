import httpx
import logging

logger = logging.getLogger(__name__)

class CRMService:
    """
    CRM Sync (Auto Lead Update)
    Automatically creates leads, updates status, and adds notes from calls.
    """

    @staticmethod
    def extract_lead_info(transcript: str) -> dict:
        """
        Extracts lead information using simple heuristics or could be wired to an LLM.
        """
        text = transcript.lower()
        interest = "general"
        status = "new"

        if "home loan" in text:
            interest = "home loan"
        elif "credit card" in text:
            interest = "credit card"

        if "interested" in text or "buy" in text or "yes" in text:
            status = "interested"

        return {
            "interest": interest,
            "status": status,
            "notes": f"Extracted from transcript: {transcript[:50]}..."
        }

    @staticmethod
    async def push_to_crm(call_data: dict, webhook_url: str = "https://crm-system/api/leads"):
        async with httpx.AsyncClient() as client:
            try:
                await client.post(
                    webhook_url,
                    json=call_data
                )
                logger.info(f"Successfully pushed to CRM: {call_data.get('interest')}")
            except httpx.RequestError as e:
                logger.error(f"Failed to push to CRM: {e}")

    @staticmethod
    async def sync_call(call_id: str, company_id: int, transcript: str):
        """
        Full async pipeline: Extractor -> Push to CRM.
        """
        lead_data = CRMService.extract_lead_info(transcript)
        lead_data["call_id"] = call_id
        lead_data["company_id"] = company_id
        
        # Fire-and-forget push
        await CRMService.push_to_crm(lead_data)
        
        return lead_data
