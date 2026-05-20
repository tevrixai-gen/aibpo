class ComplianceWorker:
    @staticmethod
    async def process_event(payload: dict) -> dict:
        return {
            "is_compliant": True,
            "violations": []
        }
