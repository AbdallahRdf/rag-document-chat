import uuid
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.ingest import IngestResponse
from app.db.session import get_db_session
from app.services.ingestion_service import process_and_store_document
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()

ALLOWED_MIME_TYPES = {"text/plain", "text/markdown", "application/pdf"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

@router.post("/ingest", response_model=IngestResponse)
async def ingest(
    file: UploadFile = File(...),
    chunk_size: int = Form(300),
    chunk_overlap: int = Form(50),
    chat_id: uuid.UUID | None = None,
    db_session: AsyncSession = Depends(get_db_session),
    user: User = Depends(get_current_user)
):
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=415, detail="Unsupported file format")
    
    file_bytes = await file.read()

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File size exceeds 10MB limit")
    
    try:
        chunks_count = await process_and_store_document(
            file_bytes=file_bytes,
            file_name=file.filename,
            content_type=file.content_type,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            user_id=user.id,
            db_session=db_session,
            chat_id=chat_id
        )
    except ValueError as err:
        raise HTTPException(status_code=422, detail=str(err))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {exc}")
    
    return IngestResponse(
        status="ok", 
        chunks_processed=chunks_count, 
        message="Document ingested successfully and stored in DB"
    )