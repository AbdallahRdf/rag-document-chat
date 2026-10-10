from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
import psycopg
from app.services.chat_service import process_chat_query, process_chat_stream
from app.schemas.chat import ChatResponse, ChatRequest
from app.db.session import get_db_connection

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, db: psycopg.AsyncConnection = Depends(get_db_connection)):
    result = await process_chat_query(
        prompt=payload.prompt, 
        top_k=payload.top_k, 
        db=db
    )

    return ChatResponse(
        answer=result["answer"],
        model=result["model"],
        sources=result["sources"]
    )


@router.post(
    "/chat/stream", 
    response_class=StreamingResponse, 
    responses={
        200: {
            "description": "Returns a Server-Sent Events (SSE) stream of JSON metadata and text chunks.",
            "content": {
                "text/event-stream": {
                    "example": 'data: {"type": "metadata", "sources": [...], "model": "the used model"}\n\ndata: {"type": "content", "text": "Hello"}\n\n'
                }
            }
        }
    }
)
async def stream(payload: ChatRequest, db: psycopg.AsyncConnection = Depends(get_db_connection)):
    stream = process_chat_stream(
        prompt=payload.prompt, 
        top_k=payload.top_k, 
        db=db
    )

    return StreamingResponse(stream, media_type="text/event-stream")