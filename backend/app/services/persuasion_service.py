# app/services/persuasion_service.py

class PersuasionService:
    def analyze_customer_interest(self, transcript: str):
        if "interested" in transcript.lower():
            return {
                "score": 90,
                "intent": "high_interest"
            }

        return {
            "score": 40,
            "intent": "low_interest"
        }