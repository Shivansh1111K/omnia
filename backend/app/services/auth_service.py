"""Authentication service — register, login, token refresh, password reset."""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import (
    hash_password, verify_password, create_access_token, create_refresh_token,
    decode_token, generate_secure_token, hash_token,
)
from app.core.exceptions import (
    InvalidCredentialsError, TokenExpiredError, InvalidTokenError,
    EmailAlreadyExistsError, UsernameAlreadyExistsError, AccountDisabledError,
    UserNotFoundError, BadRequestError,
)
from app.models.user import User, UserStatus
from app.repositories import (
    UserRepository, RefreshTokenRepository, PasswordResetRepository, EmailVerificationRepository,
)
from app.config import settings
from app.core.logging_config import logger


def _now() -> datetime:
    return datetime.now(timezone.utc)


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.users = UserRepository(db)
        self.refresh_tokens = RefreshTokenRepository(db)
        self.pw_reset = PasswordResetRepository(db)
        self.email_verify = EmailVerificationRepository(db)

    async def register(
        self,
        email: str,
        username: str,
        password: str,
        full_name: Optional[str] = None,
    ) -> Tuple[User, str, str]:
        """Register a new user. Returns (user, access_token, refresh_token)."""
        email = email.lower().strip()

        if await self.users.get_by_email(email):
            raise EmailAlreadyExistsError()
        if await self.users.get_by_username(username):
            raise UsernameAlreadyExistsError()

        user = await self.users.create(
            email=email,
            username=username,
            hashed_password=hash_password(password),
            full_name=full_name,
            status=UserStatus.ACTIVE,   # set PENDING_VERIFICATION to require email confirm
            email_verified=True,        # flip to False when SMTP is configured
        )

        access, refresh, _ = await self._issue_tokens(user)
        logger.info("User registered: id={id} email={email}", id=user.id, email=email)
        return user, access, refresh

    async def login(
        self,
        email: str,
        password: str,
        ip_address: Optional[str] = None,
        device_info: Optional[str] = None,
    ) -> Tuple[User, str, str]:
        """Login with email + password. Returns (user, access_token, refresh_token)."""
        email = email.lower().strip()
        user = await self.users.get_by_email(email)

        if not user or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError()

        if not user.is_active or user.is_deleted:
            raise AccountDisabledError()

        # Update last login
        user.last_login_at = _now()
        user.last_login_ip = ip_address
        user.login_count = (user.login_count or 0) + 1
        await self.db.flush()

        access, refresh, refresh_exp = await self._issue_tokens(user, ip_address, device_info)
        logger.info("User logged in: id={id} email={email} ip={ip}", id=user.id, email=email, ip=ip_address)
        return user, access, refresh

    async def refresh_access_token(self, refresh_token_str: str) -> Tuple[str, str]:
        """Exchange a valid refresh token for a new access + refresh token pair."""
        try:
            payload = decode_token(refresh_token_str, expected_type="refresh")
        except (TokenExpiredError, InvalidTokenError):
            raise InvalidTokenError("Refresh token is invalid or expired")

        token_hash = hash_token(refresh_token_str)
        db_token = await self.refresh_tokens.get_by_hash(token_hash)
        if not db_token or not db_token.is_valid:
            raise InvalidTokenError("Refresh token has been revoked")

        user = await self.users.get_by_id(payload["sub"])
        if not user or not user.is_active:
            raise AccountDisabledError()

        # Rotate token — revoke old, issue new
        db_token.is_revoked = True
        db_token.revoked_at = _now()
        await self.db.flush()

        access, refresh, _ = await self._issue_tokens(user, db_token.ip_address, db_token.device_info)
        return access, refresh

    async def logout(self, refresh_token_str: str) -> None:
        token_hash = hash_token(refresh_token_str)
        db_token = await self.refresh_tokens.get_by_hash(token_hash)
        if db_token:
            db_token.is_revoked = True
            db_token.revoked_at = _now()
            await self.db.flush()

    async def logout_all(self, user_id: str) -> None:
        await self.refresh_tokens.revoke_all_for_user(user_id)

    async def request_password_reset(self, email: str) -> Optional[str]:
        """Create a password-reset token. Returns plaintext token (send via email)."""
        user = await self.users.get_by_email(email.lower().strip())
        if not user:
            return None   # Don't reveal whether email exists

        await self.pw_reset.invalidate_user_tokens(user.id)
        token = generate_secure_token(32)
        expires = _now() + timedelta(minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES)
        await self.pw_reset.create(
            user_id=user.id,
            token_hash=hash_token(token),
            expires_at=expires,
        )
        logger.info("Password reset requested for user {id}", id=user.id)
        return token

    async def reset_password(self, token: str, new_password: str) -> User:
        db_token = await self.pw_reset.get_valid_by_hash(hash_token(token))
        if not db_token:
            raise InvalidTokenError("Password reset link is invalid or has expired")

        user = await self.users.get_by_id(db_token.user_id)
        if not user:
            raise UserNotFoundError()

        user.hashed_password = hash_password(new_password)
        db_token.is_used = True
        db_token.used_at = _now()
        await self.refresh_tokens.revoke_all_for_user(user.id)
        await self.db.flush()

        logger.info("Password reset completed for user {id}", id=user.id)
        return user

    async def change_password(self, user: User, current_password: str, new_password: str) -> None:
        if not verify_password(current_password, user.hashed_password):
            raise BadRequestError("Current password is incorrect")
        user.hashed_password = hash_password(new_password)
        await self.refresh_tokens.revoke_all_for_user(user.id)
        await self.db.flush()

    async def verify_email(self, token: str) -> User:
        db_token = await self.email_verify.get_valid_by_hash(hash_token(token))
        if not db_token:
            raise InvalidTokenError("Email verification link is invalid or expired")
        user = await self.users.get_by_id(db_token.user_id)
        if not user:
            raise UserNotFoundError()
        user.email_verified = True
        user.email_verified_at = _now()
        user.status = UserStatus.ACTIVE
        db_token.is_used = True
        await self.db.flush()
        return user

    # ── Internal ─────────────────────────────────────────────────────────────

    async def _issue_tokens(
        self,
        user: User,
        ip_address: Optional[str] = None,
        device_info: Optional[str] = None,
    ) -> Tuple[str, str, datetime]:
        extra = {"role": user.role, "email": user.email}
        access = create_access_token(user.id, extra_claims=extra)
        refresh, exp = create_refresh_token(user.id)
        await self.refresh_tokens.create(
            user_id=user.id,
            token_hash=hash_token(refresh),
            expires_at=exp,
            ip_address=ip_address,
            device_info=device_info,
        )
        return access, refresh, exp
