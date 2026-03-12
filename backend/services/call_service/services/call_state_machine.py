import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class CallStateMachine:
    """
    Layer 6: FSM State Machine (Redis + call graph).
    Handles GREET→QUALIFY→OFFER→CLOSE without LLM for 70% of calls.
    """
    def __init__(self):
        # Define the graph: current_state -> {intent: next_state}
        self.transitions = {
            "GREETING": {
                "emi_query": "QUALIFY_EMI",
                "payment_issue": "QUALIFY_PAYMENT",
                "angry_customer": "ESCALATE",
                "general_query": "LLM_FALLBACK"
            },
            "QUALIFY_EMI": {
                "confirm_identity": "OFFER_PLAN",
                "deny_identity": "CLOSE_NEGATIVE",
                "angry_customer": "ESCALATE"
            },
            "OFFER_PLAN": {
                "accept": "CLOSE_POSITIVE",
                "reject": "LLM_FALLBACK",
                "angry_customer": "ESCALATE"
            }
        }
        
        # Pre-recorded responsive phrases for FSM states
        self.state_responses = {
            "GREETING": "Namaste, main Voice AI assistant hoon. Main aapki EMI ya payment mein kaise madad kar sakta hoon?",
            "QUALIFY_EMI": "Kya main aapka registered mobile number confirm kar sakta hoon?",
            "OFFER_PLAN": "Aapke liye hamare paas ek special monthly plan hai. Kya aap isse active karna chahenge?",
            "CLOSE_POSITIVE": "Dhanyavad! Aapka plan active ho gaya hai. Shubh din.",
            "LLM_FALLBACK": "Ek moment dijiye, main check karke batata hoon..."
        }

    def get_next_state(self, current_state: str, intent: str) -> str:
        """Determines the next state based on the current state and detected intent."""
        next_state = self.transitions.get(current_state, {}).get(intent, "LLM_FALLBACK")
        logger.info(f"FSM Transition: {current_state} --({intent})--> {next_state}")
        return next_state

    def get_response_for_state(self, state: str) -> str:
        """Returns the pre-defined response for a state."""
        return self.state_responses.get(state, "Main samajh nahi paya, kripya phir se kahiye.")

call_fsm = CallStateMachine()
