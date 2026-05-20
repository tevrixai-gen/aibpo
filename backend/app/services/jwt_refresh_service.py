from datetime import datetime, timedelta
import jwt
from app.core.config import settings


class JWTRefreshService:

    @staticmethod
    def generate_refresh_token(user_id: str):
        payload = {
            "sub": user_id,
            "type": "refresh",
            "exp": datetime.utcnow() + timedelta(days=30)
        }

        return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)