# core/circuit_breaker.py

import time
import logging

logger = logging.getLogger(__name__)

class CircuitBreaker:
    def __init__(self, failure_threshold=5, recovery_time=30):
        self.failures = 0
        self.failure_threshold = failure_threshold
        self.last_failure_time = None
        self.recovery_time = recovery_time

    def can_execute(self):
        if self.failures < self.failure_threshold:
            return True

        if time.time() - self.last_failure_time > self.recovery_time:
            logger.info("Circuit Breaker: Attempting recovery.")
            self.failures = 0
            return True

        return False

    def record_failure(self):
        self.failures += 1
        self.last_failure_time = time.time()
        logger.warning(f"Circuit Breaker: Failure recorded ({self.failures}/{self.failure_threshold})")

    def record_success(self):
        if self.failures > 0:
            logger.info("Circuit Breaker: Resetting after success.")
        self.failures = 0
