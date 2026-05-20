from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator
from typing import Optional, Any, Dict, List
from uuid import UUID
import re

class ResponseBase(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None

class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    full_name: Optional[str] = None
    role: Optional[str] = None
    is_super_admin: bool = False
    company_id: Optional[UUID] = None
    tenant_id: Optional[UUID] = None

class AuthResponseData(BaseModel):
    access_token: str
    refresh_token: str
    user: UserResponse

class AuthResponse(ResponseBase):
    data: AuthResponseData

class CompanyRegistrationSchema(BaseModel):
    # Public registration fields
    company_name: str = Field(
        ..., 
        min_length=2, 
        max_length=255,
        description="Company name must be between 2-255 characters"
    )
    company_slug: Optional[str] = Field(
        None,
        min_length=2,
        max_length=100,
        description="URL-friendly company identifier (lowercase, hyphens only)"
    )
    admin_first_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="First name must be 1-100 characters"
    )
    admin_last_name: Optional[str] = Field(
        None,
        max_length=100,
        description="Last name must be max 100 characters"
    )
    admin_email: EmailStr = Field(
        ...,
        description="Valid email address required"
    )
    admin_password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="Password must be 8-128 characters with uppercase, lowercase, digit, and special character"
    )
    admin_phone: Optional[str] = Field(
        None,
        max_length=20,
        description="Phone number (20 chars max, numeric/hyphens/spaces)"
    )

    # Optional Company Profile fields (satisfies DB NOT NULL constraints)
    country: str = Field(
        "India",
        max_length=100,
        description="Country name"
    )
    support_email: Optional[EmailStr] = Field(
        None,
        description="Support email (defaults to admin_email if not provided)"
    )
    support_phone: Optional[str] = Field(
        None,
        max_length=50,
        description="Support phone (defaults to admin_phone if not provided)"
    )

    # Legacy fields for backward compatibility
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    password: Optional[str] = None

    @field_validator("company_name")
    @classmethod
    def validate_company_name(cls, v: str) -> str:
        """Ensure company name contains valid characters"""
        if not re.match(r"^[a-zA-Z0-9\s\-&.,'()]+$", v):
            raise ValueError("Company name contains invalid characters")
        return v.strip()

    @field_validator("company_slug")
    @classmethod
    def validate_company_slug(cls, v: Optional[str]) -> Optional[str]:
        """Ensure company slug is URL-friendly"""
        if v is None:
            return None
        
        # Allow only lowercase letters, numbers, and hyphens
        if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", v):
            raise ValueError("Company slug must be lowercase letters, numbers, and hyphens only")
        
        # Prevent slug from being only hyphens
        if v.replace("-", "") == "":
            raise ValueError("Company slug cannot be empty after removing hyphens")
        
        return v

    @field_validator("admin_first_name")
    @classmethod
    def validate_first_name(cls, v: str) -> str:
        """Ensure first name contains valid characters"""
        if not re.match(r"^[a-zA-Z\s\-']+$", v):
            raise ValueError("First name must contain only letters, spaces, hyphens, and apostrophes")
        return v.strip()

    @field_validator("admin_last_name")
    @classmethod
    def validate_last_name(cls, v: Optional[str]) -> Optional[str]:
        """Ensure last name contains valid characters"""
        if v is None:
            return None
        
        if not re.match(r"^[a-zA-Z\s\-']+$", v):
            raise ValueError("Last name must contain only letters, spaces, hyphens, and apostrophes")
        return v.strip()

    @field_validator("admin_password")
    @classmethod
    def validate_password_complexity(cls, v: str) -> str:
        """Enforce password complexity requirements: uppercase, lowercase, digit, special"""
        errors = []
        
        if not re.search(r"[A-Z]", v):
            errors.append("uppercase letter")
        if not re.search(r"[a-z]", v):
            errors.append("lowercase letter")
        if not re.search(r"\d", v):
            errors.append("digit")
        if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\",.<>?/\\|`~]", v):
            errors.append("special character")
        
        if errors:
            raise ValueError(f"Password must contain at least one {', '.join(errors)}")
        
        # Prevent common patterns
        if re.search(r"(.)\1{2,}", v):
            raise ValueError("Password cannot contain 3+ repeating characters")
        
        return v

    @field_validator("admin_phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """Allow only valid phone number characters"""
        if v is None:
            return None
        
        if not re.match(r"^[0-9\s\-\+\(\)]+$", v):
            raise ValueError("Phone number can only contain digits, spaces, hyphens, plus, and parentheses")
        
        # Must have at least 10 digits
        digit_count = len(re.sub(r"\D", "", v))
        if digit_count < 10:
            raise ValueError("Phone number must contain at least 10 digits")
        
        return v

class LoginSchema(BaseModel):
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=1, max_length=128, description="User password")

    @field_validator("password")
    @classmethod
    def validate_password_not_empty(cls, v: str) -> str:
        """Ensure password is not just whitespace"""
        if not v.strip():
            raise ValueError("Password cannot be empty or whitespace")
        return v

class RefreshTokenSchema(BaseModel):
    refresh_token: str = Field(..., min_length=20, description="Valid refresh token required")

    @field_validator("refresh_token")
    @classmethod
    def validate_token_format(cls, v: str) -> str:
        """Ensure refresh token looks valid (contains expected JWT format)"""
        if not v or len(v) < 20:
            raise ValueError("Invalid refresh token format")
        return v.strip()

class ChangePasswordSchema(BaseModel):
    old_password: str = Field(..., min_length=1, max_length=128, description="Current password")
    new_password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="New password (8-128 chars, must differ from old password)"
    )

    @field_validator("old_password")
    @classmethod
    def validate_old_password_not_empty(cls, v: str) -> str:
        """Ensure old password is not just whitespace"""
        if not v.strip():
            raise ValueError("Old password cannot be empty")
        return v

    @field_validator("new_password")
    @classmethod
    def validate_new_password_complexity(cls, v: str) -> str:
        """Enforce password complexity: uppercase, lowercase, digit, special"""
        errors = []
        
        if not re.search(r"[A-Z]", v):
            errors.append("uppercase letter")
        if not re.search(r"[a-z]", v):
            errors.append("lowercase letter")
        if not re.search(r"\d", v):
            errors.append("digit")
        if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\",.<>?/\\|`~]", v):
            errors.append("special character")
        
        if errors:
            raise ValueError(f"Password must contain at least one {', '.join(errors)}")
        
        # Prevent common patterns
        if re.search(r"(.)\1{2,}", v):
            raise ValueError("Password cannot contain 3+ repeating characters")
        
        return v

    @model_validator(mode="after")
    def validate_passwords_differ(self) -> "ChangePasswordSchema":
        """Ensure old and new passwords are different"""
        if self.old_password == self.new_password:
            raise ValueError("New password must be different from old password")
        return self

class ForgotPasswordSchema(BaseModel):
    email: EmailStr = Field(..., description="Email address associated with account")

class ResetPasswordSchema(BaseModel):
    token: str = Field(..., min_length=20, description="Valid password reset token")
    new_password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="New password (8-128 chars with uppercase, lowercase, digit, special char)"
    )

    @field_validator("token")
    @classmethod
    def validate_token_format(cls, v: str) -> str:
        """Ensure reset token looks valid"""
        if not v or len(v) < 20:
            raise ValueError("Invalid reset token format")
        return v.strip()

    @field_validator("new_password")
    @classmethod
    def validate_new_password_complexity(cls, v: str) -> str:
        """Enforce password complexity: uppercase, lowercase, digit, special"""
        errors = []
        
        if not re.search(r"[A-Z]", v):
            errors.append("uppercase letter")
        if not re.search(r"[a-z]", v):
            errors.append("lowercase letter")
        if not re.search(r"\d", v):
            errors.append("digit")
        if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\",.<>?/\\|`~]", v):
            errors.append("special character")
        
        if errors:
            raise ValueError(f"Password must contain at least one {', '.join(errors)}")
        
        # Prevent common patterns
        if re.search(r"(.)\1{2,}", v):
            raise ValueError("Password cannot contain 3+ repeating characters")
        
        return v

class VerifyEmailSchema(BaseModel):
    token: str = Field(..., min_length=20, description="Valid email verification token")

    @field_validator("token")
    @classmethod
    def validate_token_format(cls, v: str) -> str:
        """Ensure verification token looks valid"""
        if not v or len(v) < 20:
            raise ValueError("Invalid verification token format")
        return v.strip()

class VerifyOtpSchema(BaseModel):
    phone_number: str = Field(..., min_length=10, max_length=20, description="Phone number")
    otp: str = Field(..., min_length=4, max_length=10, description="One-time password")

    @field_validator("phone_number")
    @classmethod
    def validate_phone_format(cls, v: str) -> str:
        """Ensure phone number contains only digits and basic formatting"""
        if not re.match(r"^[0-9\s\-\+\(\)]+$", v):
            raise ValueError("Phone number contains invalid characters")
        
        digit_count = len(re.sub(r"\D", "", v))
        if digit_count < 10:
            raise ValueError("Phone number must contain at least 10 digits")
        
        return v

    @field_validator("otp")
    @classmethod
    def validate_otp_format(cls, v: str) -> str:
        """Ensure OTP contains only digits"""
        if not re.match(r"^\d+$", v):
            raise ValueError("OTP must contain only digits")
        
        if not (4 <= len(v) <= 10):
            raise ValueError("OTP must be 4-10 digits")
        
        return v
