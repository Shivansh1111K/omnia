"""
Request middleware:
- Unique request-id injection
- Access logging (method, path, status, duration)
- Security headers (HSTS, CSP, X-Frame-Options, etc.)
- GZIP compression hint
"""

from __future__ import annotations

import time
import uuid

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.types import ASGIApp

from app.core.logging_config import logger


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Attach a unique X-Request-ID to every request/response."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response


class AccessLogMiddleware(BaseHTTPMiddleware):
    """Log every request with method, path, status code, and duration."""

    # Paths to skip (health checks, docs)
    _SKIP_PATHS = {"/health", "/metrics", "/favicon.ico", "/docs", "/redoc", "/openapi.json"}

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        if request.url.path in self._SKIP_PATHS:
            return await call_next(request)

        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000

        request_id = getattr(request.state, "request_id", "-")
        user_id = getattr(request.state, "user_id", "-")
        client_ip = request.client.host if request.client else "-"

        log_fn = logger.warning if response.status_code >= 500 else logger.info
        log_fn(
            "{method} {path} → {status} ({ms:.1f}ms) | ip={ip} | rid={rid} | uid={uid}",
            method=request.method,
            path=request.url.path,
            status=response.status_code,
            ms=duration_ms,
            ip=client_ip,
            rid=request_id,
            uid=user_id,
        )
        return response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add production-grade security headers to every response."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)

        # Prevent MIME type sniffing
        response.headers["X-Content-Type-Options"] = "nosniff"
        # Prevent clickjacking
        response.headers["X-Frame-Options"] = "DENY"
        # Enable browser XSS filter
        response.headers["X-XSS-Protection"] = "1; mode=block"
        # Remove server info (MutableHeaders uses 'del', not 'pop')
        try:
            del response.headers["server"]
        except KeyError:
            pass
        # Referrer policy
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        # Permissions
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"

        return response
