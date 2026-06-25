"""
Custom application exceptions and FastAPI exception handlers.
All domain errors subclass AppException so they get consistent JSON responses.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging_config import logger


# ─── Base ────────────────────────────────────────────────────────────────────

class AppException(Exception):
    """Base class for all application exceptions."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "INTERNAL_ERROR"
    message: str = "An unexpected error occurred"

    def __init__(
        self,
        message: Optional[str] = None,
        detail: Optional[Any] = None,
        status_code: Optional[int] = None,
    ) -> None:
        self.message = message or self.__class__.message
        self.detail = detail
        if status_code:
            self.status_code = status_code
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "success": False,
            "error": {
                "code": self.error_code,
                "message": self.message,
            },
        }
        if self.detail is not None:
            payload["error"]["detail"] = self.detail
        return payload


# ─── 400 Bad Request ─────────────────────────────────────────────────────────

class BadRequestError(AppException):
    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "BAD_REQUEST"
    message = "Bad request"


class ValidationError(BadRequestError):
    error_code = "VALIDATION_ERROR"
    message = "Validation failed"


# ─── 401 Unauthorized ────────────────────────────────────────────────────────

class UnauthorizedError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "UNAUTHORIZED"
    message = "Authentication required"


class InvalidCredentialsError(UnauthorizedError):
    error_code = "INVALID_CREDENTIALS"
    message = "Invalid email or password"


class TokenExpiredError(UnauthorizedError):
    error_code = "TOKEN_EXPIRED"
    message = "Token has expired"


class InvalidTokenError(UnauthorizedError):
    error_code = "INVALID_TOKEN"
    message = "Invalid or malformed token"


# ─── 403 Forbidden ───────────────────────────────────────────────────────────

class ForbiddenError(AppException):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = "FORBIDDEN"
    message = "You do not have permission to perform this action"


class AccountDisabledError(ForbiddenError):
    error_code = "ACCOUNT_DISABLED"
    message = "Your account has been disabled"


class EmailNotVerifiedError(ForbiddenError):
    error_code = "EMAIL_NOT_VERIFIED"
    message = "Please verify your email address before continuing"


# ─── 404 Not Found ───────────────────────────────────────────────────────────

class NotFoundError(AppException):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "NOT_FOUND"
    message = "Resource not found"


class UserNotFoundError(NotFoundError):
    error_code = "USER_NOT_FOUND"
    message = "User not found"


class ProviderNotFoundError(NotFoundError):
    error_code = "PROVIDER_NOT_FOUND"
    message = "AI provider not found"


class ConversationNotFoundError(NotFoundError):
    error_code = "CONVERSATION_NOT_FOUND"
    message = "Conversation not found"


# ─── 409 Conflict ────────────────────────────────────────────────────────────

class ConflictError(AppException):
    status_code = status.HTTP_409_CONFLICT
    error_code = "CONFLICT"
    message = "Resource already exists"


class EmailAlreadyExistsError(ConflictError):
    error_code = "EMAIL_EXISTS"
    message = "An account with this email already exists"


class UsernameAlreadyExistsError(ConflictError):
    error_code = "USERNAME_EXISTS"
    message = "This username is already taken"


# ─── 413 Payload Too Large ───────────────────────────────────────────────────

class FileTooLargeError(AppException):
    status_code = status.HTTP_413_REQUEST_ENTITY_TOO_LARGE
    error_code = "FILE_TOO_LARGE"
    message = "File exceeds the maximum allowed size"


# ─── 422 Unprocessable ───────────────────────────────────────────────────────

class UnprocessableError(AppException):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    error_code = "UNPROCESSABLE"
    message = "Unable to process the request"


# ─── 429 Too Many Requests ───────────────────────────────────────────────────

class RateLimitError(AppException):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    error_code = "RATE_LIMIT_EXCEEDED"
    message = "Too many requests — please slow down"


# ─── 500 / 502 / 503 ────────────────────────────────────────────────────────

class InternalError(AppException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code = "INTERNAL_ERROR"
    message = "An internal server error occurred"


class AIProviderError(AppException):
    status_code = status.HTTP_502_BAD_GATEWAY
    error_code = "AI_PROVIDER_ERROR"
    message = "AI provider returned an error"


class AIProviderUnavailableError(AppException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    error_code = "AI_PROVIDER_UNAVAILABLE"
    message = "AI provider is currently unavailable"


class NoAIProviderConfiguredError(AppException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    error_code = "NO_AI_PROVIDER"
    message = "No AI provider is configured. Add an API key in Settings."


# ─── Handlers ────────────────────────────────────────────────────────────────

def _error_response(
    status_code: int,
    error_code: str,
    message: str,
    detail: Any = None,
    request_id: Optional[str] = None,
) -> JSONResponse:
    body: Dict[str, Any] = {
        "success": False,
        "error": {"code": error_code, "message": message},
    }
    if detail is not None:
        body["error"]["detail"] = detail
    if request_id:
        body["request_id"] = request_id
    return JSONResponse(status_code=status_code, content=body)


def register_exception_handlers(app: FastAPI) -> None:
    """Attach all exception handlers to the FastAPI app."""

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        request_id = getattr(request.state, "request_id", None)
        logger.warning(
            "AppException [{code}]: {msg}",
            code=exc.error_code,
            msg=exc.message,
            request_id=request_id,
        )
        return _error_response(
            exc.status_code, exc.error_code, exc.message, exc.detail, request_id
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        request_id = getattr(request.state, "request_id", None)
        STATUS_MAP = {
            400: "BAD_REQUEST",
            401: "UNAUTHORIZED",
            403: "FORBIDDEN",
            404: "NOT_FOUND",
            405: "METHOD_NOT_ALLOWED",
            409: "CONFLICT",
            422: "UNPROCESSABLE",
            429: "RATE_LIMIT_EXCEEDED",
            500: "INTERNAL_ERROR",
        }
        code = STATUS_MAP.get(exc.status_code, "HTTP_ERROR")
        logger.warning("HTTP {status}: {detail}", status=exc.status_code, detail=exc.detail)
        return _error_response(exc.status_code, code, str(exc.detail), None, request_id)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        request_id = getattr(request.state, "request_id", None)
        errors = []
        for err in exc.errors():
            loc = " → ".join(str(p) for p in err["loc"] if p != "body")
            errors.append({"field": loc, "message": err["msg"], "type": err["type"]})
        logger.warning("Validation error on {path}: {errors}", path=request.url.path, errors=errors)
        return _error_response(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "VALIDATION_ERROR",
            "Request validation failed",
            errors,
            request_id,
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        request_id = getattr(request.state, "request_id", None)
        logger.exception(
            "Unhandled exception on {path}: {exc}",
            path=request.url.path,
            exc=str(exc),
        )
        return _error_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "INTERNAL_ERROR",
            "An unexpected error occurred",
            None,
            request_id,
        )
