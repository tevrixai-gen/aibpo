import asyncio
import logging
from typing import Callable, Any

logger = logging.getLogger(__name__)

async def with_timeout(func: Callable, timeout: float = 2.0) -> Any:
    """
    Enforces latency budgets. Kills the task if it takes longer than the timeout.
    """
    try:
        return await asyncio.wait_for(func(), timeout)
    except asyncio.TimeoutError:
        logger.error(f"Task {func.__name__} timed out after {timeout}s")
        raise Exception(f"Latency Budget Exceeded ({timeout}s)")
