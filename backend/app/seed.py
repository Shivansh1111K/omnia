"""
Seed script — runs once on startup to create:
  • Default admin user
  • Default system settings
  • uploads/ and logs/ directories
"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select

from app.config import settings
from app.core.logging_config import logger
from app.core.security import hash_password
from app.database import AsyncSessionLocal
from app.models.file import SystemSetting
from app.models.user import User, UserRole, UserStatus


async def seed_admin() -> None:
    async with AsyncSessionLocal() as db:
        try:
            result = await db.execute(
                select(User).where(User.email == settings.ADMIN_EMAIL.lower())
            )
            admin = result.scalars().first()

            if not admin:
                admin = User(
                    email=settings.ADMIN_EMAIL.lower(),
                    username=settings.ADMIN_USERNAME,
                    hashed_password=hash_password(settings.ADMIN_PASSWORD),
                    full_name="System Administrator",
                    role=UserRole.ADMIN,
                    status=UserStatus.ACTIVE,
                    is_active=True,
                    is_superuser=True,
                    email_verified=True,
                    email_verified_at=datetime.now(timezone.utc),
                )
                db.add(admin)
                await db.commit()
                logger.info(
                    "✅ Admin user created: email={email}",
                    email=settings.ADMIN_EMAIL,
                )
            else:
                logger.info("ℹ️  Admin user already exists — skipping seed")

        except Exception as exc:
            await db.rollback()
            logger.error("Failed to seed admin user: {exc}", exc=exc)
            raise


async def seed_system_settings() -> None:
    defaults = {
        "app_name": settings.APP_NAME,
        "app_version": settings.APP_VERSION,
        "maintenance_mode": "false",
        "allow_registration": "true",
        "max_conversations_per_user": "100",
        "max_messages_per_conversation": "1000",
    }

    async with AsyncSessionLocal() as db:
        try:
            for key, value in defaults.items():
                result = await db.execute(
                    select(SystemSetting).where(SystemSetting.key == key)
                )
                if not result.scalars().first():
                    db.add(SystemSetting(key=key, value=value))
            await db.commit()
            logger.info("✅ System settings seeded")
        except Exception as exc:
            await db.rollback()
            logger.warning("Failed to seed system settings: {exc}", exc=exc)


async def run_all_seeds() -> None:
    await seed_admin()
    await seed_system_settings()
