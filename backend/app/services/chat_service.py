from fastapi.concurrency import run_in_threadpool
import psycopg
from app.services.vector_store import search_similar_chunks
from app.services.llm import generate_answer, generate_streaming_answer
from app.core.ml import embedding_service
import json

async def process_chat_query(prompt: str, top_k: int, db: psycopg.AsyncConnection) -> dict:
    embeddings = await run_in_threadpool(embedding_service.generate_embeddings, prompt)
    context_chunks = await search_similar_chunks(db, embeddings, top_k)
    llm_response = await generate_answer(prompt=prompt, context_chunks=context_chunks)
    
    return {
        "answer": llm_response["content"],
        "model": llm_response["model"],
        "sources": context_chunks
    }

async def process_chat_stream(prompt: str, top_k: int, db: psycopg.AsyncConnection):
    embeddings = await run_in_threadpool(embedding_service.generate_embeddings, prompt)
    context_chunks = await search_similar_chunks(db, embeddings, top_k)

    metadata_payload = json.dumps({
        "type": "metadata",
        "sources": context_chunks,
        "model": "openai/gpt-oss-20b"
    })
    yield f"data: {metadata_payload}\n\n"

    stream = generate_streaming_answer(prompt=prompt, context_chunks=context_chunks)
    
    async for chunk in stream:
        yield chunk