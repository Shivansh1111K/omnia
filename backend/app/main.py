"""
FastAPI application factory — wires everything together.
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging_config import logger
from app.core.middleware import (
    AccessLogMiddleware,
    RequestIDMiddleware,
    SecurityHeadersMiddleware,
)
from app.database import create_tables
from app.routers import ai, auth, dashboard, files, notifications, settings as settings_router, users


# ─── Lifespan ────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Startup and shutdown logic."""
    logger.info("🚀 Starting {name} v{ver} [{env}]",
                name=settings.APP_NAME, ver=settings.APP_VERSION, env=settings.APP_ENV)

    # Ensure DB tables exist (use Alembic migrations in production)
    await create_tables()

    # Seed default admin + system settings
    try:
        from app.seed import run_all_seeds
        await run_all_seeds()
    except Exception as exc:
        logger.warning("Seed failed (non-fatal): {exc}", exc=exc)

    # Ensure upload directory exists
    settings.upload_path.mkdir(parents=True, exist_ok=True)
    settings.log_path.mkdir(parents=True, exist_ok=True)

    logger.info("✅ Application ready — docs at /docs")
    yield

    logger.info("🛑 Application shutting down")


# ─── App factory ─────────────────────────────────────────────────────────────

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="""
## AI SaaS Platform — Backend API

### Features
- 🔐 **JWT Authentication** — access + refresh tokens with rotation
- 🤖 **Multi-Provider AI** — Anthropic, OpenAI, Gemini, Groq, Mistral, Cohere + more
- 🔑 **Auto-detect provider** — just paste any API key, backend detects the provider
- 💬 **Chat** — sync + Server-Sent Events streaming
- 🎙️ **Voice** — Speech-to-Text (Whisper) + Text-to-Speech (OpenAI TTS)
- 👥 **User Management** — roles, soft-delete, avatar upload
- 📊 **Dashboard** — stats, charts, audit logs
- 🔔 **Notifications** — in-app notification system
- 📁 **File Upload** — validated, stored, served

### Auth
All protected routes require `Authorization: Bearer <access_token>`.
Get a token from `POST /api/v1/auth/login`.

### AI Provider Setup
1. Call `POST /api/v1/ai/providers` with your API key — no need to specify the provider type, it's auto-detected.
2. Set `is_default: true` to make it the default for all chat calls.
3. Or pass `provider_id` on each chat request to select a specific provider.
        """,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
        contact={"name": "Support", "email": "support@example.com"},
        license_info={"name": "MIT"},
    )

    # ── Middleware (order matters — outermost first) ───────────────────────
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(AccessLogMiddleware)
    app.add_middleware(RequestIDMiddleware)
    app.add_middleware(GZipMiddleware, minimum_size=1000)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-Total-Count"],
    )

    # ── Exception handlers ────────────────────────────────────────────────
    register_exception_handlers(app)

    # ── Routers ───────────────────────────────────────────────────────────
    prefix = settings.API_V1_PREFIX
    app.include_router(auth.router,          prefix=prefix)
    app.include_router(users.router,         prefix=prefix)
    app.include_router(ai.router,            prefix=prefix)
    app.include_router(dashboard.router,     prefix=prefix)
    app.include_router(notifications.router, prefix=prefix)
    app.include_router(files.router,         prefix=prefix)
    app.include_router(settings_router.router, prefix=prefix)

    # ── Static file serving (uploaded files) ─────────────────────────────
    try:
        app.mount("/uploads", StaticFiles(directory=str(settings.upload_path)), name="uploads")
    except RuntimeError:
        logger.warning("uploads/ directory not found — skipping static mount")

    # ── Health / root ─────────────────────────────────────────────────────
    @app.get("/health", tags=["Health"], include_in_schema=False)
    async def health():
        return {
            "status": "healthy",
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "env": settings.APP_ENV,
        }

    @app.get("/", tags=["Root"], include_in_schema=False)
    async def root():
        return {
            "message": f"Welcome to {settings.APP_NAME} API",
            "version": settings.APP_VERSION,
            "docs": "/docs",
            "health": "/health",
        }

    return app


app = create_app()


# ─── Entry point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
        access_log=False,   # handled by our middleware
    )
