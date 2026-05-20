# app/services/whatsapp_service.py

import httpx


class WhatsAppService:
    def __init__(self, api_url: str, api_key: str):
        self.api_url = api_url
        self.api_key = api_key

    async def send_message(self, phone: str, message: str):
        payload = {
            "phone": phone,
            "message": message
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }

        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                self.api_url,
                json=payload,
                headers=headers
            )

        return response.json()

# app/services/whatsapp_service.py

class WhatsAppService:

    @staticmethod
    async def send_template_message(phone_number: str, template_name: str, variables: dict):
        return {
            "success": True,
            "phone_number": phone_number,
            "template_name": template_name,
            "message_id": "wa-msg-123456"
        }