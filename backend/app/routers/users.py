"""User management endpoints."""
from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_active_user, require_admin
from app.models.user import User
from app.schemas.common import MessageResponse, SuccessResponse, paginate
from app.schemas.user import UserAdminUpdate, UserListFilter, UserRead, UserSettingsRead, UserSettingsUpdate, UserUpdate
from app.services import FileService, UserService

router = APIRouter(prefix="/users", tags=["Users"])


# ─── Current user ────────────────────────────────────────────────────────────

@router.get("/me", response_model=SuccessResponse[UserRead])
async def get_my_profile(user: User = Depends(get_current_active_user)):
    return {"success": True, "data": user}


@router.put("/me", response_model=SuccessResponse[UserRead])
async def update_my_profile(body: UserUpdate, user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    svc = UserService(db)
    updated = await svc.update_profile(user.id, **body.model_dump(exclude_none=True))
    return {"success": True, "data": updated}


@router.post("/me/avatar", response_model=SuccessResponse[UserRead])
async def upload_avatar(file: UploadFile = File(...), user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    file_svc = FileService(db)
    db_file = await file_svc.upload(user.id, file, purpose="avatar", is_public=True)
    user_svc = UserService(db)
    updated = await user_svc.update_avatar(user.id, db_file.file_url)
    return {"success": True, "data": updated, "message": "Avatar updated"}


@router.get("/me/settings", response_model=SuccessResponse[UserSettingsRead])
async def get_my_settings(user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    svc = UserService(db)
    s = await svc.get_settings(user.id)
    return {"success": True, "data": s}


@router.put("/me/settings", response_model=SuccessResponse[UserSettingsRead])
async def update_my_settings(body: UserSettingsUpdate, user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    svc = UserService(db)
    updated = await svc.update_settings(user.id, **body.model_dump(exclude_none=True))
    return {"success": True, "data": updated}


# ─── Admin: user management ───────────────────────────────────────────────────

@router.get("", response_model=dict, dependencies=[Depends(require_admin)])
async def list_users(filters: UserListFilter = Depends(), db: AsyncSession = Depends(get_db)):
    svc = UserService(db)
    users, total = await svc.list_users(**filters.model_dump())
    return {
        "success": True,
        **paginate([UserRead.model_validate(u).model_dump() for u in users], total, filters.page, filters.page_size),
    }


@router.get("/{user_id}", response_model=SuccessResponse[UserRead], dependencies=[Depends(require_admin)])
async def get_user(user_id: str, db: AsyncSession = Depends(get_db)):
    svc = UserService(db)
    user = await svc.get_profile(user_id)
    return {"success": True, "data": user}


@router.put("/{user_id}", response_model=SuccessResponse[UserRead], dependencies=[Depends(require_admin)])
async def admin_update_user(user_id: str, body: UserAdminUpdate, db: AsyncSession = Depends(get_db)):
    svc = UserService(db)
    updated = await svc.admin_update(user_id, **body.model_dump(exclude_none=True))
    return {"success": True, "data": updated}


@router.delete("/{user_id}", response_model=MessageResponse, dependencies=[Depends(require_admin)])
async def delete_user(user_id: str, db: AsyncSession = Depends(get_db)):
    svc = UserService(db)
    await svc.delete_user(user_id)
    return {"success": True, "message": "User deleted"}
