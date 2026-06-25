"""File upload and management endpoints."""
from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from fastapi.responses import FileResponse
from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.common import MessageResponse, SuccessResponse, paginate
from app.schemas.dashboard import FileRead
from app.services import FileService
from app.core.exceptions import NotFoundError

router = APIRouter(prefix="/files", tags=["Files"])


@router.post("/upload", response_model=SuccessResponse[FileRead], status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
    purpose: str = Form(default="general"),
    is_public: bool = Form(default=False),
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload any file (image, PDF, CSV, etc.).
    Max size is configured via MAX_FILE_SIZE_MB env var (default 10 MB).
    """
    svc = FileService(db)
    db_file = await svc.upload(user.id, file, purpose=purpose, is_public=is_public)
    return {"success": True, "data": FileRead.model_validate(db_file), "message": "File uploaded"}


@router.get("", response_model=dict)
async def list_files(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    svc = FileService(db)
    files, total = await svc.list_files(user.id, page, page_size)
    return {
        "success": True,
        **paginate([FileRead.model_validate(f).model_dump() for f in files], total, page, page_size),
    }


@router.get("/{file_id}", response_model=SuccessResponse[FileRead])
async def get_file_info(
    file_id: str,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    from app.repositories import FileRepository
    repo = FileRepository(db)
    f = await repo.get_by_id(file_id)
    if not f or (f.user_id != user.id and not f.is_public):
        raise NotFoundError("File not found")
    return {"success": True, "data": FileRead.model_validate(f)}


@router.delete("/{file_id}", response_model=MessageResponse)
async def delete_file(
    file_id: str,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    svc = FileService(db)
    await svc.delete(user.id, file_id)
    return {"success": True, "message": "File deleted"}
