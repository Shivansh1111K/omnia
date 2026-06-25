"""
Security utilities:
- Password hashing with bcrypt
- JWT access + refresh token creation / verification
- API-key encryption (Fernet symmetric)
- Request signature verification
"""

from __future__ import annotations

import base64
import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional, Tuple

import bcrypt as _bcrypt
from cryptography.fernet import Fernet, InvalidToken
from jose import ExpiredSignatureError, JWTError, jwt

from app.config import settings
from app.core.exceptions import InvalidTokenError, TokenExpiredError
from app.core.logging_config import logger


# ─── Password ────────────────────────────────────────────────────────────────

def hash_password(plain: str) -> str:
    # bcrypt max 72 bytes — truncate safely
    encoded = plain.encode("utf-8")[:72]
    return _bcrypt.hashpw(encoded, _bcrypt.gensalt(rounds=12)).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        encoded = plain.encode("utf-8")[:72]
        return _bcrypt.checkpw(encoded, hashed.encode("utf-8"))
    except Exception:
        return False


def validate_password_strength(password: str) -> Tuple[bool, str]:
    """Return (ok, reason). Enforce basic password policy."""
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter"
    if not any(c.islower() for c in password):
        return False, "Password must contain at least one lowercase letter"
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one digit"
    return True, "OK"


# ─── JWT ─────────────────────────────────────────────────────────────────────

def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def create_access_token(
    subject: str,
    extra_claims: Optional[Dict[str, Any]] = None,
    expires_delta: Optional[timedelta] = None,
) -> str:
    exp = _utcnow() + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload: Dict[str, Any] = {
        "sub": str(subject),
        "iat": _utcnow(),
        "exp": exp,
        "type": "access",
        "jti": str(uuid.uuid4()),
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(
    subject: str,
    expires_delta: Optional[timedelta] = None,
) -> Tuple[str, datetime]:
    """Returns (token_string, expiry_datetime)."""
    exp = _utcnow() + (
        expires_delta or timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )
    payload: Dict[str, Any] = {
        "sub": str(subject),
        "iat": _utcnow(),
        "exp": exp,
        "type": "refresh",
        "jti": str(uuid.uuid4()),
    }
    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token, exp


def decode_token(token: str, expected_type: str = "access") -> Dict[str, Any]:
    """Decode and validate a JWT. Raises TokenExpiredError / InvalidTokenError."""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except ExpiredSignatureError:
        raise TokenExpiredError()
    except JWTError as exc:
        logger.debug("JWT decode error: {exc}", exc=str(exc))
        raise InvalidTokenError()

    if payload.get("type") != expected_type:
        raise InvalidTokenError(f"Expected '{expected_type}' token")

    return payload


def get_token_subject(token: str) -> str:
    payload = decode_token(token)
    sub = payload.get("sub")
    if not sub:
        raise InvalidTokenError("Token missing subject")
    return sub


# ─── One-time secure tokens (password reset / email verify) ──────────────────

def generate_secure_token(length: int = 32) -> str:
    return secrets.token_urlsafe(length)


def hash_token(token: str) -> str:
    """Store hashed versions of one-time tokens in DB (never plaintext)."""
    return hashlib.sha256(token.encode()).hexdigest()


# ─── API Key Encryption ──────────────────────────────────────────────────────
#
# AI provider API keys are stored AES-encrypted in the DB.
# The Fernet key is derived from SECRET_KEY so rotating SECRET_KEY
# invalidates all stored keys (require re-entry).

def _get_fernet() -> Fernet:
    # Fernet needs a 32-byte URL-safe base64 key
    raw = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
    fernet_key = base64.urlsafe_b64encode(raw)
    return Fernet(fernet_key)


def encrypt_api_key(plaintext: str) -> str:
    """Encrypt an API key for DB storage. Returns base64 ciphertext."""
    return _get_fernet().encrypt(plaintext.encode()).decode()


def decrypt_api_key(ciphertext: str) -> str:
    """Decrypt an API key retrieved from DB. Returns plaintext."""
    try:
        return _get_fernet().decrypt(ciphertext.encode()).decode()
    except InvalidToken as exc:
        raise ValueError("Failed to decrypt API key — SECRET_KEY may have changed") from exc


def mask_api_key(key: str) -> str:
    """Return a masked version for display: 'sk-ant-...XYZ'."""
    if len(key) <= 8:
        return "****"
    return key[:7] + "..." + key[-4:]
