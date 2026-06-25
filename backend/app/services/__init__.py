"""Dashboard, User, File, and Notification services."""
from __future__ import annotations
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.exceptions import NotFoundError, UserNotFoundError, FileTooLargeError, BadRequestError
from app.core.logging_config import logger
from app.models.notification import NotificationType
from app.repositories import (
    UserRepository, AIProviderRepository, ConversationRepository,
    NotificationRepository, AuditLogRepository, FileRepository, UserSettingRepository,
)


def _now():
    return datetime.now(timezone.utc)


# ─── Dashboard Service ────────────────────────────────────────────────────────

class DashboardService:
    def __init__(self, db: AsyncSession):
        self.users = UserRepository(db)
        self.providers = AIProviderRepository(db)
        self.conversations = ConversationRepository(db)
        self.audit_logs = AuditLogRepository(db)
        self.notifications = NotificationRepository(db)

    async def get_stats(self) -> Dict[str, Any]:
        total_users = await self.users.count()
        active_users = await self.users.count_active()
        total_convs = await self.conversations.count()
        convs_today = await self.conversations.count_today()
        msgs_today = await self.conversations.count_messages_today()
        providers_count = await self.providers.count_configured()
        new_users_week = await self.users.count_new_this_week()
        return {
            "total_users": total_users,
            "active_users": active_users,
            "total_conversations": total_convs,
            "total_messages": 0,
            "total_tokens_used": 0,
            "ai_providers_configured": providers_count,
            "conversations_today": convs_today,
            "messages_today": msgs_today,
            "new_users_this_week": new_users_week,
        }

    async def get_charts(self) -> Dict[str, Any]:
        """Generate last-30-days time series data."""
        from sqlalchemy import select, func
        from app.models.conversation import Conversation, Message
        from app.database import AsyncSession as _S

        days = 30
        today = _now().date()
        labels = [(today - timedelta(days=i)).isoformat() for i in range(days - 1, -1, -1)]

        # Placeholder counts — real implementation would do date-bucketed SQL
        msgs_per_day = [{"date": d, "value": 0} for d in labels]
        tokens_per_day = [{"date": d, "value": 0} for d in labels]
        user_activity = [{"date": d, "value": 0} for d in labels]

        return {
            "messages_per_day": msgs_per_day,
            "tokens_per_day": tokens_per_day,
            "provider_usage": [],
            "user_activity": user_activity,
        }

    async def get_activity(self, limit: int = 20) -> Dict[str, Any]:
        logs = await self.audit_logs.get_recent(limit)
        items = []
        for log in logs:
            items.append({
                "id": log.id,
                "action": log.action,
                "resource_type": log.resource_type,
                "status": log.status,
                "created_at": log.created_at,
                "user_name": None,
                "user_avatar": None,
            })
        return {"items": items, "total": len(items)}


# ─── User Service ─────────────────────────────────────────────────────────────

class UserService:
    def __init__(self, db: AsyncSession):
        self.users = UserRepository(db)
        self.settings = UserSettingRepository(db)

    async def get_profile(self, user_id: str):
        user = await self.users.get_by_id(user_id)
        if not user or user.is_deleted:
            raise UserNotFoundError()
        return user

    async def update_profile(self, user_id: str, **kwargs) -> Any:
        user = await self.users.get_by_id(user_id)
        if not user:
            raise UserNotFoundError()
        return await self.users.update(user, **{k: v for k, v in kwargs.items() if v is not None})

    async def update_avatar(self, user_id: str, avatar_url: str) -> Any:
        user = await self.users.get_by_id(user_id)
        if not user:
            raise UserNotFoundError()
        user.avatar_url = avatar_url
        await self.users.db.flush()
        return user

    async def get_settings(self, user_id: str):
        return await self.settings.get_or_create(user_id)

    async def update_settings(self, user_id: str, **kwargs):
        setting = await self.settings.get_or_create(user_id)
        return await self.settings.update(setting, **{k: v for k, v in kwargs.items() if v is not None})

    async def list_users(self, **kwargs) -> Tuple[List, int]:
        return await self.users.search(**kwargs)

    async def admin_update(self, target_user_id: str, **kwargs) -> Any:
        user = await self.users.get_by_id(target_user_id)
        if not user:
            raise UserNotFoundError()
        return await self.users.update(user, **{k: v for k, v in kwargs.items() if v is not None})

    async def delete_user(self, target_user_id: str) -> None:
        user = await self.users.get_by_id(target_user_id)
        if not user:
            raise UserNotFoundError()
        await self.users.soft_delete(user)


# ─── File Service ─────────────────────────────────────────────────────────────

class FileService:
    def __init__(self, db: AsyncSession):
        self.files = FileRepository(db)

    async def upload(
        self,
        user_id: str,
        file: UploadFile,
        purpose: Optional[str] = None,
        is_public: bool = False,
    ) -> Any:
        # Validate size
        contents = await file.read()
        if len(contents) > settings.max_file_size_bytes:
            raise FileTooLargeError(f"File exceeds {settings.MAX_FILE_SIZE_MB} MB limit")

        # Generate stored filename
        ext = Path(file.filename or "file").suffix
        stored_name = f"{uuid.uuid4().hex}{ext}"
        file_path = settings.upload_path / stored_name

        # Write to disk
        with open(file_path, "wb") as f:
            f.write(contents)

        file_url = f"/uploads/{stored_name}"

        db_file = await self.files.create(
            user_id=user_id,
            original_name=file.filename or stored_name,
            stored_name=stored_name,
            file_path=str(file_path),
            file_url=file_url,
            mime_type=file.content_type or "application/octet-stream",
            file_size=len(contents),
            is_public=is_public,
            purpose=purpose,
        )
        logger.info("File uploaded: id={id} user={u} size={s}", id=db_file.id, u=user_id, s=len(contents))
        return db_file

    async def delete(self, user_id: str, file_id: str) -> None:
        files, _ = await self.files.get_user_files(user_id)
        target = next((f for f in files if f.id == file_id), None)
        if not target:
            raise NotFoundError("File not found")
        # Remove from disk
        try:
            Path(target.file_path).unlink(missing_ok=True)
        except Exception:
            pass
        await self.files.delete(target)

    async def list_files(self, user_id: str, page: int = 1, page_size: int = 20):
        return await self.files.get_user_files(user_id, page, page_size)


# ─── Notification Service ─────────────────────────────────────────────────────

class NotificationService:
    def __init__(self, db: AsyncSession):
        self.notifications = NotificationRepository(db)

    async def create(
        self,
        user_id: str,
        title: str,
        message: Optional[str] = None,
        ntype: NotificationType = NotificationType.INFO,
        link: Optional[str] = None,
        extra: Optional[dict] = None,
    ):
        return await self.notifications.create(
            user_id=user_id, type=ntype, title=title,
            message=message, link=link, extra=extra,
        )

    async def list(self, user_id: str, unread_only: bool = False, page: int = 1, page_size: int = 20):
        return await self.notifications.get_user_notifications(user_id, unread_only, page, page_size)

    async def count_unread(self, user_id: str) -> int:
        return await self.notifications.count_unread(user_id)

    async def mark_read(self, user_id: str, notification_id: str):
        notifs, _ = await self.notifications.get_user_notifications(user_id)
        target = next((n for n in notifs if n.id == notification_id), None)
        if not target:
            raise NotFoundError("Notification not found")
        target.is_read = True
        target.read_at = _now()
        await self.notifications.db.flush()
        return target

    async def mark_all_read(self, user_id: str) -> int:
        return await self.notifications.mark_all_read(user_id)

    async def delete(self, user_id: str, notification_id: str) -> None:
        notifs, _ = await self.notifications.get_user_notifications(user_id)
        target = next((n for n in notifs if n.id == notification_id), None)
        if not target:
            raise NotFoundError("Notification not found")
        await self.notifications.delete(target)


# ─── Audit Service ────────────────────────────────────────────────────────────

class AuditService:
    def __init__(self, db: AsyncSession):
        self.logs = AuditLogRepository(db)

    async def log(
        self,
        action: str,
        user_id: Optional[str] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        status: str = "success",
        old_values: Optional[dict] = None,
        new_values: Optional[dict] = None,
        error_message: Optional[str] = None,
        duration_ms: Optional[int] = None,
    ) -> None:
        try:
            await self.logs.create(
                action=action, user_id=user_id, resource_type=resource_type,
                resource_id=resource_id, ip_address=ip_address, user_agent=user_agent,
                status=status, old_values=old_values, new_values=new_values,
                error_message=error_message, duration_ms=duration_ms,
            )
        except Exception as e:
            logger.warning("Failed to write audit log: {e}", e=e)

    async def list(self, page: int = 1, page_size: int = 20):
        return await self.logs.get_paginated(page, page_size)
