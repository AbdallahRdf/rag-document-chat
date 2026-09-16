from fastapi import APIRouter, Depends
from fastapi.concurrency import run_in_threadpool
import psycopg
from app.schemas.ingest import IngestRequest, IngestResponse
from app.services.chunker import chunk_text
from app.services.vector_store import save_document_chunks
from app.core.ml import embedding_service
from app.db.session import get_db_connection

router = APIRouter()

@router.post("/ingest", response_model=IngestResponse)
async def ingest(payload: IngestRequest, db: psycopg.AsyncConnection = Depends(get_db_connection)):
    chunks = chunk_text(payload.content, payload.chunk_size, payload.chunk_overlap)
    embeddings = await run_in_threadpool(embedding_service.generate_embeddings, chunks)
    await save_document_chunks(db, embeddings, chunks)
    return IngestResponse(
        status="ok", 
        chunks_processed=len(chunks), 
        message="Ingestion completed successfully"
    )