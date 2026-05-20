class AgentGuardrailService:

    BLOCKED_PATTERNS = [
        "credit card number",
        "cvv",
        "otp",
        "upi pin",
        "password"
    ]

    @staticmethod
    async def validate_response(response_text: str):
        lower_text = response_text.lower()

        for pattern in AgentGuardrailService.BLOCKED_PATTERNS:
            if pattern in lower_text:
                return False

        return True