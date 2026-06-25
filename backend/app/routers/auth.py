"""Auth endpoints."""
from fastapi import APIRouter, BackgroundTasks, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.auth import (
    ChangePasswordRequest, ForgotPasswordRequest, LoginRequest,
    RefreshRequest, RegisterRequest, ResetPasswordRequest,
    TokenResponse, VerifyEmailRequest,
)
from app.schemas.common import MessageResponse, SuccessResponse
from app.schemas.user import UserRead
from app.services.auth_service import AuthService
from app.services import AuditService

router = APIRouter(prefix="/auth", tags=["Auth"])


def _client_ip(request: Request) -> str:
    return (request.headers.get("X-Forwarded-For") or "").split(",")[0].strip() or (request.client.host if request.client else "")


@router.post("/register", response_model=SuccessResponse[dict], status_code=status.HTTP_201_CREATED)
async def register(body: RegisterRequest, request: Request, db: AsyncSession = Depends(get_db)):
    svc = AuthService(db)
    user, access, refresh = await svc.register(body.email, body.username, body.password, body.full_name)
    return {
        "success": True,
        "data": {
            "user": UserRead.model_validate(user).model_dump(),
            "access_token": access,
            "refresh_token": refresh,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        },
        "message": "Account created successfully",
    }


@router.post("/login", response_model=SuccessResponse[dict])
async def login(body: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    svc = AuthService(db)
    user, access, refresh = await svc.login(body.email, body.password, _client_ip(request))
    return {
        "success": True,
        "data": {
            "user": UserRead.model_validate(user).model_dump(),
            "access_token": access,
            "refresh_token": refresh,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        },
    }


@router.post("/refresh", response_model=SuccessResponse[dict])
async def refresh_token(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    svc = AuthService(db)
    access, refresh = await svc.refresh_access_token(body.refresh_token)
    return {
        "success": True,
        "data": {
            "access_token": access,
            "refresh_token": refresh,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        },
    }


@router.post("/logout", response_model=MessageResponse)
async def logout(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    svc = AuthService(db)
    await svc.logout(body.refresh_token)
    return {"success": True, "message": "Logged out successfully"}


@router.post("/logout-all", response_model=MessageResponse)
async def logout_all(user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    svc = AuthService(db)
    await svc.logout_all(user.id)
    return {"success": True, "message": "All sessions terminated"}


@router.get("/me", response_model=SuccessResponse[UserRead])
async def get_me(user: User = Depends(get_current_active_user)):
    return {"success": True, "data": user}


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(body: ForgotPasswordRequest, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    svc = AuthService(db)
    token = await svc.request_password_reset(body.email)
    if token:
        # In production: background_tasks.add_task(email_service.send_reset, body.email, token)
        pass
    # Always return success (don't reveal if email exists)
    return {"success": True, "message": "If that email is registered, a reset link has been sent"}


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(body: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    svc = AuthService(db)
    await svc.reset_password(body.token, body.new_password)
    return {"success": True, "message": "Password reset successfully. Please log in."}


@router.post("/change-password", response_model=MessageResponse)
async def change_password(body: ChangePasswordRequest, user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    svc = AuthService(db)
    await svc.change_password(user, body.current_password, body.new_password)
    return {"success": True, "message": "Password changed. All other sessions have been terminated."}


@router.post("/verify-email", response_model=MessageResponse)
async def verify_email(body: VerifyEmailRequest, db: AsyncSession = Depends(get_db)):
    svc = AuthService(db)
    await svc.verify_email(body.token)
    return {"success": True, "message": "Email verified successfully"}
