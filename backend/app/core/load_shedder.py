import psutil
import logging

logger = logging.getLogger(__name__)

class LoadShedder:
    @staticmethod
    def should_reject(threshold: float = 85.0) -> bool:
        """
        Check global system CPU load.
        If it exceeds threshold (e.g., 85%), reject non-critical new traffic.
        """
        cpu_usage = psutil.cpu_percent(interval=None)
        if cpu_usage > threshold:
            logger.critical(f"LOAD SHEDDING ACTIVE: CPU at {cpu_usage}% > {threshold}%")
            return True
        return False
