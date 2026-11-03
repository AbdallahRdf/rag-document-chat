import os
import uuid
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.document_parser import parse_document
from app.services.chunker import chunk_text
from app.services.vector_store import save_document_chunks
from app.services.file_service import save_file_to_disk
from app.models.file import File
from app.core.ml import embedding_service

async def process_and_store_document(
    file_bytes: bytes,
    file_name: str,
    content_type: str,
    chunk_size: int,
    chunk_overlap: int,
    user_id: uuid.UUID,
    db_session: AsyncSession,
    chat_id: uuid.UUID = None
) -> int:
    text_content = await run_in_threadpool(parse_document, file_bytes, content_type)
    if not text_content.strip():
        raise ValueError("The document contains no extractable text.")
    
    chunks = chunk_text(text_content, chunk_size, chunk_overlap)
    embeddings = await run_in_threadpool(embedding_service.generate_embeddings, chunks)

    file_path, file_size = await run_in_threadpool(save_file_to_disk, file_bytes, file_name)

    try:
        db_file: File = File(
            user_id=user_id,
            chat_id=chat_id,
            filename=file_name,
            file_path=file_path,
            file_size=file_size
        )
        db_session.add(db_file)
        await db_session.flush()

        await save_document_chunks(db_session, db_file.id, embeddings, chunks)
        await db_session.commit()

        return len(chunks)
    except Exception:
        await db_session.rollback()
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
        raise
