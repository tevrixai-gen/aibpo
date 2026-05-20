# core/performance.py

import json
import zlib
import random
from typing import Any, Optional


def get_ttl_with_jitter(base_ttl: int, jitter_percent: float = 0.1) -> int:
    """
    Returns a TTL with added jitter to prevent cache stampedes.
    Default jitter is 10% of base_ttl.
    """
    jitter = int(base_ttl * jitter_percent)
    return base_ttl + random.randint(-jitter, jitter)


def compress_json(data: Any) -> bytes:
    """
    Compresses JSON data using zlib.
    """
    json_str = json.dumps(data)
    return zlib.compress(json_str.encode('utf-8'))


def decompress_json(compressed_data: bytes) -> Any:
    """
    Decompresses zlib-compressed JSON data.
    """
    if not compressed_data:
        return None
    json_str = zlib.decompress(compressed_data).decode('utf-8')
    return json.loads(json_str)


class RedisCircuitBreaker:
    """
    Basic circuit breaker for Redis operations.
    """
    def __init__(self, max_failures: int = 5, recovery_timeout: int = 30):
        self.max_failures = max_failures
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.last_failure_time = 0
        self.is_open = False

    def report_failure(self):
        import time
        self.failure_count += 1
        self.last_failure_time = time.time()
        if self.failure_count >= self.max_failures:
            self.is_open = True

    def report_success(self):
        self.failure_count = 0
        self.is_open = False

    def can_execute(self) -> bool:
        import time
        if not self.is_open:
            return True
        
        if time.time() - self.last_failure_time > self.recovery_timeout:
            # Half-open state
            return True
            
        return False
