import time
import logging
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class ApiLoggingMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request, call_next):
        start = time.time()
        response = await call_next(request)
        duration = round(time.time() - start, 4)

        logger.info({
            "path": request.url.path,
            "method": request.method,
            "status_code": response.status_code,
            "duration": duration
        })

        return response