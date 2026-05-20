import logging

logger = logging.getLogger(__name__)

class GoalEngine:
    """
    Goal-Driven Conversation Engine.
    Forces the AI to guide the user towards a specific business outcome (Sales/Support).
    """
    def next_step(self, goal: str, state: dict) -> str:
        # Example: Real estate lead qualification
        if goal == "real_estate":
            if "name" not in state:
                return "Before we begin, may I know your name?"

            if "budget" not in state:
                return "To find the perfect property, what is your budget range?"

            if "location" not in state:
                return "Which city or area are you primarily interested in?"

            if "intent" not in state:
                return "Are you looking to buy, or are you looking to rent?"

            return "Great! I have all the details. Let me connect you with our specialist."

        # Default fallback if goal is met or no specific goal
        return None
