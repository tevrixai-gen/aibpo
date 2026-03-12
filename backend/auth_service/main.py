from fastapi import FastAPI, HTTPException, Depends, Body
from pydantic import BaseModel
from auth_service.jwt_manager import jwt_manager
import logging
from infrastructure.database.mysql_client import mysql_client
from infrastructure.database.models import User
from sqlalchemy import select
from passlib.context import CryptContext

logger = logging.getLogger(__name__)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

app = FastAPI(title="Voice AI Platform - Auth Service")

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

@app.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    async for session in mysql_client.get_session():
        result = await session.execute(select(User).where(User.email == request.username))
        user = result.scalars().first()

        if not user or not pwd_context.verify(request.password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        token = jwt_manager.create_access_token(data={"sub": user.email, "role": user.role})
        return {"access_token": token, "token_type": "bearer"}
    
    raise HTTPException(status_code=500, detail="Database session unavailable")

@app.get("/validate")
async def validate_token(token: str):
    payload = jwt_manager.decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return payload

@app.get("/health")
async def health():
    return {"status": "auth_ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
