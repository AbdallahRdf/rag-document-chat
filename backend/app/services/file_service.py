import uuid
from pathlib import Path
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, desc

from app.models.file import File
from app.utils.pagination import encode_cursor, decode_cursor


UPLOAD_DIR = Path("./storage/uploads")

def save_file_to_disk(file_bytes: bytes, original_filename: str) -> tuple[str, int]:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    file_extension = Path(original_filename).suffix
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = UPLOAD_DIR / unique_filename

    with open(file_path, "wb") as f:
        f.write(file_bytes)

    return str(file_path), len(file_bytes)


async def get_files(user_id: uuid.UUID, limit: int, cursor: str | None, db_session: AsyncSession) -> dict:
    stmt = (
        select(File)
        .where(File.user_id == user_id)
        .order_by(desc(File.created_at), desc(File.id))
        .limit(limit + 1)
    )

    if cursor:
        try:
            cursor_time, cursor_id = decode_cursor(cursor)
            stmt = stmt.where(
                (File.created_at < cursor_time) |
                ((File.created_at == cursor_time) & (File.id < cursor_id))
            )
        except Exception as e:
            raise HTTPException(
                status_code=400, 
                detail="Invalid pagination cursor format"
            ) from e

    result = await db_session.execute(stmt)
    files = result.scalars().all()

    next_cursor = None
    if len(files) > limit:
        files = files[:limit] 
        last_file = files[-1]
        next_cursor = encode_cursor(last_file.created_at, last_file.id)

    return {
        "items": files,
        "next_cursor": next_cursor
    }


async def get_file_by_id(file_id: uuid.UUID, user_id: uuid.UUID, db_session: AsyncSession, ) -> File:
    result = await db_session.execute(
        select(File).where(
            File.id == file_id,
            File.user_id == user_id,
        )
    )
    file_record = result.scalar_one_or_none()
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")
    return file_record


async def delete_file(file_id: uuid.UUID, user_id: uuid.UUID, db_session: AsyncSession):
    result = await db_session.execute(
        select(File)
        .where(File.id == file_id)
        .where(File.user_id == user_id)
    )
    file_record = result.scalar_one_or_none()
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")
    
    file_path = Path(file_record.file_path)
    if file_path.exists():
        file_path.unlink()

    await db_session.delete(file_record)
    await db_session.commit()