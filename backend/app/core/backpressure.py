import logging

logger = logging.getLogger(__name__)

class Backpressure:
    @staticmethod
    def should_drop(queue_size: int) -> bool:
        """
        Drop incoming requests if the system queue size is critically high.
        Prevents cascading failure.
        """
        if queue_size > 1000:
            logger.critical(f"BACKPRESSURE ACTIVATED. Queue size {queue_size} > 1000. Shedding load.")
            return True
        return False
