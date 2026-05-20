import logging

logger = logging.getLogger(__name__)

class CallStateMachine:
    TRANSITIONS = {
        "INIT": ["STT", "END"],
        "STT": ["LLM", "END", "HUMAN_HANDOFF"],
        "LLM": ["TTS", "END"],
        "TTS": ["STT", "END"]
    }

    @staticmethod
    def validate(current: str, next_state: str):
        if next_state not in CallStateMachine.TRANSITIONS.get(current, []):
            logger.critical(f"STATE MACHINE VIOLATION: Invalid transition {current} -> {next_state}")
            raise Exception(f"Invalid transition {current} -> {next_state}")
        
        logger.info(f"Valid transition: {current} -> {next_state}")
        return True
