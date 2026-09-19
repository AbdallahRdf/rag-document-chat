from fastapi.concurrency import run_in_threadpool
import psycopg
from app.services.document_parser import parse_document
from app.services.chunker import chunk_text
from app.services.vector_store import save_document_chunks
from app.core.ml import embedding_service

async def process_and_store_document(
    file_bytes: bytes,
    content_type: str,
    chunk_size: int,
    chunk_overlap: int,
    db: psycopg.AsyncConnection
) -> int:
    text_content = await run_in_threadpool(parse_document, file_bytes, content_type)
    if not text_content.strip():
        raise ValueError("The document contains no extractable text.")

    chunks = chunk_text(text_content, chunk_size, chunk_overlap)

    embeddings = await run_in_threadpool(embedding_service.generate_embeddings, chunks)

    await save_document_chunks(db, embeddings, chunks)

    return len(chunks)