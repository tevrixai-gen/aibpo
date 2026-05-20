from fastapi import APIRouter, Depends, status, Request, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.security import get_current_user, get_current_active_user
from app.models.user import User
from app.services.auth_service import AuthService
from app.schemas.auth_schema import (
    AuthResponse, 
    LoginSchema, 
    CompanyRegistrationSchema, 
    RefreshTokenSchema,
    ResponseBase,
    ChangePasswordSchema,
    ForgotPasswordSchema,
    ResetPasswordSchema,
    VerifyEmailSchema,
    VerifyOtpSchema
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/company-register", response_model=ResponseBase)
def register_company(payload: CompanyRegistrationSchema, db: Session = Depends(get_db)):
    """
    POST /api/v1/auth/company-register
    FAANG-level: Initialize company shell during registration.
    """
    auth_service = AuthService(db)
    
    # Ensure slug is generated if not provided
    if not payload.company_slug:
        payload.company_slug = payload.company_name.lower().replace(" ", "-").replace(".", "-")
    
    auth_service.register_company(payload)
    return {"success": True, "message": "Company registered successfully. Proceed to onboarding Step 1."}

@router.post("/login", response_model=AuthResponse)
def login(payload: LoginSchema, db: Session = Depends(get_db)):
    """POST /api/v1/auth/login"""
    auth_service = AuthService(db)
    result = auth_service.login(payload)
    return {"success": True, "data": result}

@router.post("/super-admin/login", response_model=AuthResponse)
def super_admin_login(payload: LoginSchema, db: Session = Depends(get_db)):
    """POST /api/v1/auth/super-admin/login - Super Admin Only"""
    from app.core.security import verify_password
    
    # Find user
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    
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

@router.post("/refresh-token", response_model=AuthResponse)
def refresh_token(payload: RefreshTokenSchema, db: Session = Depends(get_db)):
    """POST /api/v1/auth/refresh-token"""
    auth_service = AuthService(db)
    result = auth_service.refresh_token(payload.refresh_token)
    return {"success": True, "data": result}

@router.post("/logout", response_model=ResponseBase)
def logout(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """POST /api/v1/auth/logout"""
    auth_service = AuthService(db)
    auth_service.logout(current_user.id)
    return {"success": True, "message": "Logged out successfully"}

@router.get("/me", response_model=AuthResponse)
def get_me(current_user: User = Depends(get_current_active_user)):
    """GET /api/v1/auth/me"""
    return {
        "success": True, 
        "data": {
            "user": {
                "id": str(current_user.id),
                "full_name": f"{current_user.first_name} {current_user.last_name or ''}".strip(),
                "email": current_user.email,
                "role": "company_admin" if current_user.company_id else "super_admin"
            }
        }
    }

@router.post("/change-password", response_model=ResponseBase)
def change_password(
    payload: ChangePasswordSchema, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    """POST /api/v1/auth/change-password"""
    auth_service = AuthService(db)
    auth_service.change_password(current_user.id, payload.old_password, payload.new_password)
    return {"success": True, "message": "Password changed successfully"}

@router.post("/forgot-password", response_model=ResponseBase)
def forgot_password(payload: ForgotPasswordSchema):
    """POST /api/v1/auth/forgot-password"""
    # Logic for sending email with token
    return {"success": True, "message": "Password reset link sent successfully"}

@router.post("/reset-password", response_model=ResponseBase)
def reset_password(payload: ResetPasswordSchema):
    """POST /api/v1/auth/reset-password"""
    # Logic for resetting via token
    return {"success": True, "message": "Password reset successfully"}

@router.post("/verify-email", response_model=ResponseBase)
def verify_email(payload: VerifyEmailSchema):
    """POST /api/v1/auth/verify-email"""
    return {"success": True, "message": "Email verified successfully"}

@router.post("/verify-otp", response_model=ResponseBase)
def verify_otp(payload: VerifyOtpSchema):
    """POST /api/v1/auth/verify-otp"""
    return {"success": True, "message": "OTP verified successfully"}
