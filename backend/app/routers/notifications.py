"""Notification endpoints."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.common import MessageResponse, SuccessResponse, paginate
from app.schemas.dashboard import NotificationRead
from app.services import NotificationService

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=dict)
async def list_notifications(
    unread_only: bool = Query(default=False),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    svc = NotificationService(db)
    items, total = await svc.list(user.id, unread_only, page, page_size)
    unread_count = await svc.count_unread(user.id)
    return {
        "success": True,
        **paginate([NotificationRead.model_validate(n).model_dump() for n in items], total, page, page_size),
        "unread_count": unread_count,
    }


@router.get("/unread-count", response_model=SuccessResponse[dict])
async def unread_count(
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    svc = NotificationService(db)
    count = await svc.count_unread(user.id)
    return {"success": True, "data": {"count": count}}


@router.put("/{notification_id}/read", response_model=SuccessResponse[NotificationRead])
async def mark_read(
    notification_id: str,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    svc = NotificationService(db)
    notif = await svc.mark_read(user.id, notification_id)
    return {"success": True, "data": NotificationRead.model_validate(notif)}


@router.put("/read-all", response_model=MessageResponse)
async def mark_all_read(
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    svc = NotificationService(db)
    count = await svc.mark_all_read(user.id)
    return {"success": True, "message": f"{count} notifications marked as read"}


@router.delete("/{notification_id}", response_model=MessageResponse)
async def delete_notification(
    notification_id: str,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    svc = NotificationService(db)
    await svc.delete(user.id, notification_id)
    return {"success": True, "message": "Notification deleted"}
