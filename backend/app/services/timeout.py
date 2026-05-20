import time

CALL_TIMEOUT = 60

def is_timeout(start_time: float) -> bool:
    return time.time() - start_time > CALL_TIMEOUT
