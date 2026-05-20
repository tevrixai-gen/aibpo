from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse
from app.services.webhook.webhook_signature_service import WebhookSignatureService


class WebhookSignatureMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request, call_next):
        signature = request.headers.get("X-Signature")

        if signature:
            body = await request.body()
            is_valid = WebhookSignatureService.validate(
                payload=body,
                secret="webhook-secret",
                signature=signature
            )

            if not is_valid:
                return JSONResponse(
                    status_code=401,
                    content={"success": False, "message": "Invalid webhook signature"}
                )

        return await call_next(request)