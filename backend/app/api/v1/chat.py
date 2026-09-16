from fastapi import APIRouter, Depends
from fastapi.concurrency import run_in_threadpool
import psycopg
from app.schemas.chat import ChatResponse, ChatRequest
from app.core.ml import embedding_service
from app.services.vector_store import search_similar_chunks
from app.db.session import get_db_connection
from app.services.llm import generate_answer

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, db: psycopg.AsyncConnection = Depends(get_db_connection)):
    embeddings = await run_in_threadpool(embedding_service.generate_embeddings, payload.prompt)
    context_chunks = await search_similar_chunks(db, embeddings, payload.top_k)
    response = await generate_answer(prompt=payload.prompt, context_chunks=context_chunks)
    
    return ChatResponse(
        answer=response["content"],
        model=response["model"],
        sources=context_chunks
    )