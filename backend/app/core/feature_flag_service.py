import logging

logger = logging.getLogger(__name__)

# In a real environment, this would be fetched from Redis or LaunchDarkly.
# Using a local dict for the implementation phase.
FLAGS = {
    "use_cheap_model": False,
    "disable_tts": False,
    "enable_chaos_monkey": False
}

class FeatureFlagService:
    @staticmethod
    def is_enabled(flag: str) -> bool:
        enabled = FLAGS.get(flag, False)
        logger.debug(f"Feature Flag check for '{flag}': {enabled}")
        return enabled
        
    @staticmethod
    def toggle(flag: str, state: bool):
        FLAGS[flag] = state
        logger.info(f"Feature Flag '{flag}' set to {state}")
