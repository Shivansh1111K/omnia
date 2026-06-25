"""
Production logging setup using Loguru.
- Structured JSON logs in production
- Human-readable coloured logs in development
- Automatic rotation and retention
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from loguru import logger as _logger

from app.config import settings


class InterceptHandler(logging.Handler):
    """Redirect stdlib logging to loguru."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level = _logger.level(record.levelname).name
        except ValueError:
            level = record.levelno  # type: ignore[assignment]

        frame, depth = logging.currentframe(), 2
        while frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back  # type: ignore[assignment]
            depth += 1

        _logger.opt(depth=depth, exception=record.exc_info).log(level, record.getMessage())


def setup_logging() -> None:
    """Configure loguru sinks based on environment."""

    _logger.remove()

    # ── Console sink ─────────────────────────────────────────────────────────
    if settings.is_production:
        fmt = (
            '{{"time":"{time:YYYY-MM-DDTHH:mm:ss.SSSZ}",'
            '"level":"{level}",'
            '"name":"{name}",'
            '"message":"{message}",'
            '"file":"{file.name}",'
            '"line":{line}}}'
        )
    else:
        fmt = (
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> — "
            "<level>{message}</level>"
        )

    _logger.add(
        sys.stdout,
        format=fmt,
        level=settings.LOG_LEVEL,
        colorize=not settings.is_production,
        backtrace=True,
        diagnose=not settings.is_production,
    )

    # ── File sink ────────────────────────────────────────────────────────────
    log_dir = settings.log_path
    _logger.add(
        log_dir / "app.log",
        format=fmt,
        level=settings.LOG_LEVEL,
        rotation=settings.LOG_ROTATION,
        retention=settings.LOG_RETENTION,
        compression="zip",
        serialize=settings.is_production,
    )

    # Error-only file
    _logger.add(
        log_dir / "error.log",
        format=fmt,
        level="ERROR",
        rotation="50 MB",
        retention="90 days",
        compression="zip",
    )

    # ── Intercept stdlib loggers ─────────────────────────────────────────────
    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access", "fastapi", "sqlalchemy"):
        stdlib_logger = logging.getLogger(name)
        stdlib_logger.handlers = [InterceptHandler()]
        stdlib_logger.propagate = False

    _logger.info(
        "Logging configured: level={level}, env={env}",
        level=settings.LOG_LEVEL,
        env=settings.APP_ENV,
    )


# Public export — import `logger` everywhere
setup_logging()
logger = _logger
