# app/services/rl_service.py

class RLService:
    def recommend_next_action(self, customer_state: dict):
        if customer_state.get("interest_level") == "high":
            return "offer_discount"

        if customer_state.get("interest_level") == "medium":
            return "schedule_callback"

        return "end_call"