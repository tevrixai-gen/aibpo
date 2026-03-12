from fastapi import Request, HTTPException
from auth_service.jwt_manager import jwt_manager
import logging

logger = logging.getLogger(__name__)

async def verify_jwt(request: Request):
    """
    Middleware function to verify JWT tokens on incoming gateway requests.
    """
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    
    token = auth_header.split(" ")[1]
    payload = jwt_manager.decode_token(token)
    
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
        
    # Inject user/tenant info into request state
    request.state.user = payload
    return payload
