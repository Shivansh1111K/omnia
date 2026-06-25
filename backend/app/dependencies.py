"""FastAPI dependencies — injected into router handlers."""
from __future__ import annotations
from typing import Optional
from fastapi import Depends, Header, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import UnauthorizedError, ForbiddenError
from app.core.security import decode_token
from app.database import get_db
from app.models.user import User, UserRole
from app.repositories import UserRepository

_bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not credentials:
        raise UnauthorizedError("No authorization header provided")

    payload = decode_token(credentials.credentials, expected_type="access")
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedError()

    user = await UserRepository(db).get_by_id(user_id)
    if not user or not user.is_active or user.is_deleted:
        raise UnauthorizedError("User account not found or inactive")

    # Attach user_id to request state for logging
    request.state.user_id = user.id
    return user


async def get_current_active_user(
    user: User = Depends(get_current_user),
) -> User:
    if not user.is_active:
        raise UnauthorizedError("Account is disabled")
    return user


def require_role(*roles: UserRole):
    """Factory: creates a dependency that enforces role membership."""
    async def _check(user: User = Depends(get_current_active_user)) -> User:
        if user.role not in roles and not user.is_superuser:
            raise ForbiddenError(f"Requires role: {', '.join(r.value for r in roles)}")
        return user
    return _check


require_admin = require_role(UserRole.ADMIN)
require_moderator = require_role(UserRole.ADMIN, UserRole.MODERATOR)

# Optional auth — returns None if no token present
async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer),
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    if not credentials:
        return None
    try:
        payload = decode_token(credentials.credentials, expected_type="access")
        user_id = payload.get("sub")
        return await UserRepository(db).get_by_id(user_id) if user_id else None
    except Exception:
        return None
