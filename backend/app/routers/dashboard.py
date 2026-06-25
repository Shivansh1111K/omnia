"""Dashboard endpoints — stats, charts, recent activity."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_active_user, require_admin
from app.models.user import User
from app.schemas.common import SuccessResponse
from app.services import AuditService, DashboardService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=SuccessResponse[dict])
async def get_stats(
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Aggregate platform statistics.
    Returns counts of users, conversations, tokens, providers, etc.
    """
    svc = DashboardService(db)
    stats = await svc.get_stats()
    return {"success": True, "data": stats}


@router.get("/charts", response_model=SuccessResponse[dict])
async def get_charts(
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Time-series data for dashboard charts (last 30 days).
    Includes: messages_per_day, tokens_per_day, provider_usage, user_activity.
    """
    svc = DashboardService(db)
    charts = await svc.get_charts()
    return {"success": True, "data": charts}


@router.get("/activity", response_model=SuccessResponse[dict])
async def get_activity(
    limit: int = Query(default=20, ge=1, le=100),
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Recent system activity feed (latest audit log entries)."""
    svc = DashboardService(db)
    activity = await svc.get_activity(limit)
    return {"success": True, "data": activity}


@router.get("/audit-logs", response_model=dict, dependencies=[Depends(require_admin)])
async def get_audit_logs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Full paginated audit log (admin only)."""
    from app.schemas.common import paginate
    svc = AuditService(db)
    logs, total = await svc.list(page, page_size)
    return {
        "success": True,
        **paginate([{
            "id": l.id, "action": l.action, "user_id": l.user_id,
            "resource_type": l.resource_type, "resource_id": l.resource_id,
            "status": l.status, "ip_address": l.ip_address,
            "created_at": l.created_at.isoformat(),
        } for l in logs], total, page, page_size),
    }
