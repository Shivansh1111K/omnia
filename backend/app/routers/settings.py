"""System settings endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_active_user, require_admin
from app.models.file import SystemSetting
from app.models.user import User
from app.schemas.common import MessageResponse, SuccessResponse

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("", response_model=SuccessResponse[dict])
async def get_settings(
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Return all non-secret system settings."""
    result = await db.execute(
        select(SystemSetting).where(SystemSetting.is_secret == False)
    )
    rows = result.scalars().all()
    data = {r.key: r.value for r in rows}
    return {"success": True, "data": data}


@router.put("", response_model=MessageResponse, dependencies=[Depends(require_admin)])
async def update_settings(
    body: dict,
    db: AsyncSession = Depends(get_db),
):
    """Upsert system settings (admin only). Send JSON object of key→value pairs."""
    from datetime import datetime, timezone
    for key, value in body.items():
        result = await db.execute(select(SystemSetting).where(SystemSetting.key == key))
        existing = result.scalars().first()
        if existing:
            existing.value = str(value)
            existing.updated_at = datetime.now(timezone.utc)
        else:
            db.add(SystemSetting(key=key, value=str(value)))
    await db.flush()
    return {"success": True, "message": f"{len(body)} setting(s) updated"}


@router.get("/health", include_in_schema=False)
async def health():
    """Internal health check (no auth)."""
    return {"status": "ok"}
