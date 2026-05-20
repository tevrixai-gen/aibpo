from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
import logging
from uuid import UUID

from app.repositories.user_repository import UserRepository
from app.models.company import Company
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.core.security import (
    create_access_token, 
    create_refresh_token, 
    verify_password, 
    get_password_hash,
    SECRET_KEY,
    ALGORITHM
)
from app.schemas.auth_schema import CompanyRegistrationSchema, LoginSchema
from app.kafka.producer import publish_event
from app.kafka.topics import AUTH_EVENTS_TOPIC
from jose import jwt, JWTError

logger = logging.getLogger(__name__)

class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repository = UserRepository(db)

    def register_company(self, payload: CompanyRegistrationSchema) -> Dict[str, Any]:
        # Validate email is not already in use
        if self.db.query(User).filter(User.email == payload.admin_email).first():
            raise HTTPException(
                status_code=400, 
                detail="Email already registered with another account"
            )
        
        # Ensure company_slug is provided (should be validated by schema, but check anyway)
        if not payload.company_slug:
            raise HTTPException(
                status_code=400,
                detail="Company slug is required"
            )
        
        # Check for duplicate company_slug
        if self.db.query(Company).filter(Company.company_slug == payload.company_slug).first():
            raise HTTPException(
                status_code=400, 
                detail="Company slug already taken. Please choose a different slug."
            )

        try:
            # 1. Create Company
            import uuid
            company_id = uuid.uuid4()
            new_company = Company(
                id=company_id,
                tenant_id=company_id,  # For new companies, tenant_id = company_id
                company_name=payload.company_name,
                company_slug=payload.company_slug,
                company_type="startup", # default
                business_type="loan", # default
                support_email=payload.support_email or payload.admin_email,
                support_phone=payload.support_phone or payload.admin_phone or "000-000-0000",
                country=payload.country or "India",
            )
            self.db.add(new_company)
            self.db.flush()

            # 2. Create Company Admin user
            new_admin = User(
                company_id=new_company.id,
                first_name=payload.admin_first_name,
                last_name=payload.admin_last_name,
                email=payload.admin_email,
                phone=payload.admin_phone,
                password_hash=get_password_hash(payload.admin_password),
                is_active=True,
                is_super_admin=False
            )
            self.db.add(new_admin)
            self.db.commit()
            self.db.refresh(new_admin)
            
            # --- ASYNCHRONOUS DECOUPLED ACTIONS ---
            try:
                publish_event(AUTH_EVENTS_TOPIC, {
                    "event_type": "COMPANY_REGISTERED",
                    "company_id": str(new_company.id),
                    "admin_user_id": str(new_admin.id)
                })
            except Exception as kafka_error:
                logger.error(f"Failed to publish to Kafka: {str(kafka_error)}")

            return self._generate_auth_response(new_admin)
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Company Registration Failed: {str(e)}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Company Registration Failed")

    def login(self, payload: LoginSchema) -> Dict[str, Any]:
        user = self.db.query(User).filter(User.email == payload.email).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail="user not found"
            )

        if not verify_password(payload.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="password is incorrect"
            )

        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is inactive")

        return self._generate_auth_response(user)

    def refresh_token(self, refresh_token: str) -> Dict[str, Any]:
        try:
            payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
            email: str = payload.get("sub")
            if email is None:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
        except JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

        db_token = self.db.query(RefreshToken).filter(
            RefreshToken.token == refresh_token,
            RefreshToken.is_revoked == False,
            RefreshToken.expires_at > datetime.utcnow()
        ).first()

        if not db_token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token expired or revoked")

        user = self.db.query(User).filter(User.id == db_token.user_id).first()
        if not user or not user.is_active:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive")

        # Reuse existing logic to generate new tokens
        return self._generate_auth_response(user)

    def logout(self, user_id: UUID, current_token: Optional[str] = None):
        # Revoke all tokens or specific token
        query = self.db.query(RefreshToken).filter(RefreshToken.user_id == user_id)
        if current_token:
            query = query.filter(RefreshToken.token == current_token)
        
        query.update({RefreshToken.is_revoked: True})
        self.db.commit()

    def change_password(self, user_id: UUID, old_password: str, new_password: str):
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user or not verify_password(old_password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid old password")
        
        # Verify new password is different from old password
        if verify_password(new_password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New password must be different from current password")
        
        user.password_hash = get_password_hash(new_password)
        self.db.commit()
        logger.info(f"Password changed for user {user_id}")

    def _generate_auth_response(self, user: User) -> Dict[str, Any]:
        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "company_id": str(user.company_id) if user.company_id else None,
            "tenant_id": str(user.company.tenant_id) if user.company and hasattr(user.company, "tenant_id") else None,
            "is_super_admin": user.is_super_admin
        }
        
        access_token = create_access_token(token_data)
        refresh_token_str = create_refresh_token(token_data)
        
        # Store refresh token in DB
        db_refresh_token = RefreshToken(
            user_id=user.id,
            token=refresh_token_str,
            expires_at=datetime.utcnow() + timedelta(days=7)
        )
        self.db.add(db_refresh_token)
        self.db.commit()

        return {
            "access_token": access_token,
            "refresh_token": refresh_token_str,
            "token_type": "bearer",
            "user": {
                "id": str(user.id),
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "is_super_admin": user.is_super_admin,
                "company_id": str(user.company_id) if user.company_id else None,
                "tenant_id": str(user.company.tenant_id) if user.company and hasattr(user.company, "tenant_id") else None
            }
        }