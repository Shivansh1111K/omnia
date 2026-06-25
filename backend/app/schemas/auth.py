"""Authentication Pydantic schemas."""
from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator
from app.core.security import validate_password_strength


class RegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=8, max_length=128)
    full_name: Optional[str] = Field(default=None, max_length=100)

    @field_validator("password")
    @classmethod
    def validate_pwd(cls, v: str) -> str:
        ok, reason = validate_password_strength(v)
        if not ok:
            raise ValueError(reason)
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    remember_me: bool = False


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int         # seconds until access token expires


class RefreshRequest(BaseModel):
    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_pwd(cls, v: str) -> str:
        ok, reason = validate_password_strength(v)
        if not ok:
            raise ValueError(reason)
        return v


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_pwd(cls, v: str) -> str:
        ok, reason = validate_password_strength(v)
        if not ok:
            raise ValueError(reason)
        return v


class VerifyEmailRequest(BaseModel):
    token: str
