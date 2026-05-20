# Public Auth Routes - No tenant/company headers required
# These endpoints are for initial setup and super admin access

from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.services.auth_service import AuthService
from app.schemas.auth_schema import (
    AuthResponse,
    LoginSchema,
    CompanyRegistrationSchema,
    ResponseBase
)

router = APIRouter(prefix="/auth", tags=["Public Authentication"])

@router.post("/login", response_model=AuthResponse)
def public_login(payload: LoginSchema, db: Session = Depends(get_db)):
    """
    POST /auth/login - Public login endpoint (no tenant headers required)

    This endpoint allows users to login without X-Tenant-Id/X-Company-Id headers.
    After login, users should include these headers in subsequent requests.
    """
    auth_service = AuthService(db)
    result = auth_service.login(payload)
    return {"success": True, "data": result}

@router.post("/company-register", response_model=AuthResponse)
def public_company_register(payload: CompanyRegistrationSchema, db: Session = Depends(get_db)):
    """
    POST /auth/company-register - Public company registration (no tenant headers required)

    This endpoint allows new companies to register without tenant headers.
    After registration, users should use /auth/login with appropriate headers.
    """
    auth_service = AuthService(db)

    # Use the payload directly - schema now supports both formats
    # Generate slug if not provided
    if not payload.company_slug:
        payload.company_slug = payload.company_name.lower().replace(" ", "-").replace(".", "-")

    result = auth_service.register_company(payload)
    return {"success": True, "data": result, "message": "Company registered successfully"}

@router.post("/super-admin/login", response_model=AuthResponse)
def public_super_admin_login(payload: LoginSchema, db: Session = Depends(get_db)):
    """
    POST /auth/super-admin/login - Super Admin Only (no tenant headers required)

    This endpoint allows super admins to login without tenant headers.
    Super admins have full system access.
    """
    from app.core.security import verify_password

    # Find user
    user = db.query(User).filter(User.email == payload.email).first()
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

    # Verify user is super admin
    if not user.is_super_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only super admins can access this endpoint"
        )

    auth_service = AuthService(db)
    result = auth_service._generate_auth_response(user)
    return {"success": True, "data": result}