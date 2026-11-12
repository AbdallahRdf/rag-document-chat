import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, Query, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.services import file_service
from app.schemas.file import FilesPageResponse

router = APIRouter()

@router.get("/files", response_model=FilesPageResponse)
async def get_files(
    limit: int = Query(default=24, ge=1, le=100),
    cursor: str | None = None,
    db_session: AsyncSession = Depends(get_db_session)
):
    # mock user
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    return await file_service.get_files(user_id, limit, cursor, db_session)


@router.get("/files/{file_id}/download")
async def download_file(file_id: uuid.UUID, db_session: AsyncSession = Depends(get_db_session)):
    # mock user
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    file_record = await file_service.get_file_by_id(file_id, user_id, db_session)
    if not Path(file_record.file_path).exists():
        raise HTTPException(status_code=404, detail="File missing from disk")
    return FileResponse(path=file_record.file_path, filename=file_record.filename)


@router.delete("/files/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file(file_id: uuid.UUID, db_session: AsyncSession = Depends(get_db_session)):
    # mock user
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    await file_service.delete_file(file_id, user_id, db_session)