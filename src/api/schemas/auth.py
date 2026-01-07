"""
Authentication API schemas.

This module contains Pydantic models for authentication-related API requests
and responses. These schemas define the structure and validation rules for
data flowing through the authentication endpoints.

Schemas:
    LoginRequest, LoginResponse: Login endpoint models
    RegisterRequest, RegisterResponse: Registration endpoint models
    RefreshRequest, RefreshResponse: Token refresh endpoint models
    LogoutRequest: Logout endpoint model
    UserResponse: User information response model
"""

from pydantic import BaseModel, Field, field_validator


# Login
class LoginRequest(BaseModel):
    account: str = Field(..., min_length=3, max_length=50, pattern="^[a-zA-Z0-9_-]+$")
    password: str = Field(..., min_length=8)


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


# Register
class RegisterRequest(BaseModel):
    account: str = Field(..., min_length=3, max_length=50, pattern="^[a-zA-Z0-9_-]+$")
    password: str = Field(..., min_length=8)
    hospital_id: int | None = Field(None, description="Hospital ID (required for case_manager, must be None for admin)")
    role_id: int | None = Field(None, description="Role ID (defaults to viewer role if not provided)")

    @field_validator('password')
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v


class RegisterResponse(BaseModel):
    id: int
    account: str
    hospital_id: int | None

    class Config:
        from_attributes = True


# Refresh Token
class RefreshRequest(BaseModel):
    refresh_token: str


class RefreshResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


# Logout
class LogoutRequest(BaseModel):
    refresh_token: str


# User Info
class UserResponse(BaseModel):
    id: int
    account: str
    hospital_id: int | None
    roles: list[str] = []

    class Config:
        from_attributes = True
