"""Domain repositories."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import List, Optional, Tuple
from sqlalchemy import and_, func, or_, select, update
from sqlalchemy.orm import selectinload
from app.repositories.base import BaseRepository
from app.models.user import User, UserRole, UserStatus
from app.models.token import RefreshToken, PasswordResetToken, EmailVerificationToken
from app.models.ai_provider import AIProvider
from app.models.conversation import Conversation, Message, ConversationStatus
from app.models.notification import Notification
from app.models.audit_log import AuditLog
from app.models.file import UploadedFile, UserSetting


def _now() -> datetime:
    return datetime.now(timezone.utc)


# ─── User ──────────────────────────────────────────────────────────────────────

class UserRepository(BaseRepository[User]):
    model = User

    async def get_by_email(self, email: str) -> Optional[User]:
        r = await self.db.execute(select(User).where(User.email == email.lower(), User.deleted_at.is_(None)))
        return r.scalars().first()

    async def get_by_username(self, username: str) -> Optional[User]:
        r = await self.db.execute(select(User).where(User.username == username, User.deleted_at.is_(None)))
        return r.scalars().first()

    async def search(self, search: Optional[str] = None, role: Optional[UserRole] = None,
                     status: Optional[UserStatus] = None, is_active: Optional[bool] = None,
                     page: int = 1, page_size: int = 20) -> Tuple[List[User], int]:
        stmt = select(User).where(User.deleted_at.is_(None))
        if search:
            stmt = stmt.where(or_(User.email.ilike(f"%{search}%"), User.username.ilike(f"%{search}%"), User.full_name.ilike(f"%{search}%")))
        if role:
            stmt = stmt.where(User.role == role)
        if status:
            stmt = stmt.where(User.status == status)
        if is_active is not None:
            stmt = stmt.where(User.is_active == is_active)
        stmt = stmt.order_by(User.created_at.desc())
        return await self.paginate(stmt, page, page_size)

    async def count_active(self) -> int:
        r = await self.db.execute(select(func.count()).select_from(User).where(User.is_active == True, User.deleted_at.is_(None)))
        return r.scalar_one()

    async def count_new_this_week(self) -> int:
        from datetime import timedelta
        week_ago = _now() - timedelta(days=7)
        r = await self.db.execute(select(func.count()).select_from(User).where(User.created_at >= week_ago, User.deleted_at.is_(None)))
        return r.scalar_one()

    async def soft_delete(self, user: User) -> User:
        user.deleted_at = _now()
        user.is_active = False
        await self.db.flush()
        return user


# ─── Token ──────────────────────────────────────────────────────────────────────

class RefreshTokenRepository(BaseRepository[RefreshToken]):
    model = RefreshToken

    async def get_by_hash(self, token_hash: str) -> Optional[RefreshToken]:
        r = await self.db.execute(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
        return r.scalars().first()

    async def revoke_all_for_user(self, user_id: str) -> None:
        await self.db.execute(update(RefreshToken).where(RefreshToken.user_id == user_id, RefreshToken.is_revoked == False).values(is_revoked=True, revoked_at=_now()))

    async def cleanup_expired(self) -> int:
        from sqlalchemy import delete
        r = await self.db.execute(delete(RefreshToken).where(RefreshToken.expires_at < _now()))
        return r.rowcount


class PasswordResetRepository(BaseRepository[PasswordResetToken]):
    model = PasswordResetToken

    async def get_valid_by_hash(self, token_hash: str) -> Optional[PasswordResetToken]:
        r = await self.db.execute(select(PasswordResetToken).where(
            PasswordResetToken.token_hash == token_hash,
            PasswordResetToken.is_used == False,
            PasswordResetToken.expires_at > _now(),
        ))
        return r.scalars().first()

    async def invalidate_user_tokens(self, user_id: str) -> None:
        await self.db.execute(update(PasswordResetToken).where(PasswordResetToken.user_id == user_id).values(is_used=True, used_at=_now()))


class EmailVerificationRepository(BaseRepository[EmailVerificationToken]):
    model = EmailVerificationToken

    async def get_valid_by_hash(self, token_hash: str) -> Optional[EmailVerificationToken]:
        r = await self.db.execute(select(EmailVerificationToken).where(
            EmailVerificationToken.token_hash == token_hash,
            EmailVerificationToken.is_used == False,
            EmailVerificationToken.expires_at > _now(),
        ))
        return r.scalars().first()


# ─── AI Provider ──────────────────────────────────────────────────────────────

class AIProviderRepository(BaseRepository[AIProvider]):
    model = AIProvider

    async def get_user_providers(self, user_id: str) -> List[AIProvider]:
        r = await self.db.execute(select(AIProvider).where(AIProvider.user_id == user_id).order_by(AIProvider.is_default.desc(), AIProvider.created_at.desc()))
        return list(r.scalars().all())

    async def get_user_default(self, user_id: str) -> Optional[AIProvider]:
        r = await self.db.execute(select(AIProvider).where(AIProvider.user_id == user_id, AIProvider.is_default == True, AIProvider.is_active == True))
        return r.scalars().first()

    async def get_user_provider(self, user_id: str, provider_id: str) -> Optional[AIProvider]:
        r = await self.db.execute(select(AIProvider).where(AIProvider.id == provider_id, AIProvider.user_id == user_id))
        return r.scalars().first()

    async def unset_all_defaults(self, user_id: str) -> None:
        await self.db.execute(update(AIProvider).where(AIProvider.user_id == user_id).values(is_default=False))

    async def count_configured(self) -> int:
        r = await self.db.execute(select(func.count(func.distinct(AIProvider.provider_type))).where(AIProvider.is_active == True))
        return r.scalar_one()


# ─── Conversation ──────────────────────────────────────────────────────────────

class ConversationRepository(BaseRepository[Conversation]):
    model = Conversation

    async def get_user_conversations(self, user_id: str, page: int = 1, page_size: int = 20) -> Tuple[List[Conversation], int]:
        stmt = select(Conversation).where(
            Conversation.user_id == user_id,
            Conversation.status != ConversationStatus.DELETED,
            Conversation.deleted_at.is_(None),
        ).order_by(Conversation.updated_at.desc())
        return await self.paginate(stmt, page, page_size)

    async def get_with_messages(self, conv_id: str, user_id: str) -> Optional[Conversation]:
        r = await self.db.execute(
            select(Conversation)
            .options(selectinload(Conversation.messages))
            .where(Conversation.id == conv_id, Conversation.user_id == user_id, Conversation.deleted_at.is_(None))
        )
        return r.scalars().first()

    async def add_message(self, conv_id: str, **kwargs) -> Message:
        msg = Message(conversation_id=conv_id, **kwargs)
        self.db.add(msg)
        await self.db.flush()
        # Update conversation stats
        await self.db.execute(
            update(Conversation)
            .where(Conversation.id == conv_id)
            .values(
                message_count=Conversation.message_count + 1,
                total_tokens=Conversation.total_tokens + (kwargs.get("total_tokens") or 0),
                updated_at=_now(),
            )
        )
        await self.db.refresh(msg)
        return msg

    async def count_today(self) -> int:
        from datetime import date
        today = datetime.combine(date.today(), datetime.min.time()).replace(tzinfo=timezone.utc)
        r = await self.db.execute(select(func.count()).select_from(Conversation).where(Conversation.created_at >= today))
        return r.scalar_one()

    async def count_messages_today(self) -> int:
        from datetime import date
        today = datetime.combine(date.today(), datetime.min.time()).replace(tzinfo=timezone.utc)
        r = await self.db.execute(select(func.count()).select_from(Message).where(Message.created_at >= today))
        return r.scalar_one()


# ─── Notification ─────────────────────────────────────────────────────────────

class NotificationRepository(BaseRepository[Notification]):
    model = Notification

    async def get_user_notifications(self, user_id: str, unread_only: bool = False, page: int = 1, page_size: int = 20) -> Tuple[List[Notification], int]:
        stmt = select(Notification).where(Notification.user_id == user_id)
        if unread_only:
            stmt = stmt.where(Notification.is_read == False)
        stmt = stmt.order_by(Notification.created_at.desc())
        return await self.paginate(stmt, page, page_size)

    async def count_unread(self, user_id: str) -> int:
        r = await self.db.execute(select(func.count()).select_from(Notification).where(Notification.user_id == user_id, Notification.is_read == False))
        return r.scalar_one()

    async def mark_all_read(self, user_id: str) -> int:
        r = await self.db.execute(update(Notification).where(Notification.user_id == user_id, Notification.is_read == False).values(is_read=True, read_at=_now()))
        return r.rowcount


# ─── AuditLog ──────────────────────────────────────────────────────────────────

class AuditLogRepository(BaseRepository[AuditLog]):
    model = AuditLog

    async def get_recent(self, limit: int = 50) -> List[AuditLog]:
        r = await self.db.execute(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit))
        return list(r.scalars().all())

    async def get_paginated(self, page: int = 1, page_size: int = 20) -> Tuple[List[AuditLog], int]:
        stmt = select(AuditLog).order_by(AuditLog.created_at.desc())
        return await self.paginate(stmt, page, page_size)


# ─── File ──────────────────────────────────────────────────────────────────────

class FileRepository(BaseRepository[UploadedFile]):
    model = UploadedFile

    async def get_user_files(self, user_id: str, page: int = 1, page_size: int = 20) -> Tuple[List[UploadedFile], int]:
        stmt = select(UploadedFile).where(UploadedFile.user_id == user_id, UploadedFile.deleted_at.is_(None)).order_by(UploadedFile.created_at.desc())
        return await self.paginate(stmt, page, page_size)


# ─── UserSetting ─────────────────────────────────────────────────────────────

class UserSettingRepository(BaseRepository[UserSetting]):
    model = UserSetting

    async def get_by_user(self, user_id: str) -> Optional[UserSetting]:
        r = await self.db.execute(select(UserSetting).where(UserSetting.user_id == user_id))
        return r.scalars().first()

    async def get_or_create(self, user_id: str) -> UserSetting:
        setting = await self.get_by_user(user_id)
        if not setting:
            setting = await self.create(user_id=user_id)
        return setting
