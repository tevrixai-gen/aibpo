import asyncio
import logging

logger = logging.getLogger(__name__)

async def retry(func, retries=3, delay=1):
    for attempt in range(retries):
        try:
            return await func()
        except Exception as e:
            if attempt == retries - 1:
                logger.error(f"Final retry attempt failed: {e}")
                raise
            logger.warning(f"Retry attempt {attempt + 1}/{retries} failed: {e}. Retrying in {delay * (2 ** attempt)}s")
            await asyncio.sleep(delay * (2 ** attempt))
