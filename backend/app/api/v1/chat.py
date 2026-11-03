import uuid
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.chat_service import process_chat_query, process_chat_stream
from app.schemas.chat import ChatResponse, ChatRequest
from app.db.session import get_db_session

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, db_session: AsyncSession = Depends(get_db_session)):
    # mock user
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")

    result = await process_chat_query(
        prompt=payload.prompt, 
        top_k=payload.top_k,
        chat_id=payload.chat_id,
        search_all_files=payload.search_all_files,
        user_id=user_id,
        db_session=db_session
    )

    return ChatResponse(
        chat_id=result["chat_id"],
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
async def stream(payload: ChatRequest, db_session: AsyncSession = Depends(get_db_session)):
    # mock user
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    
    stream = process_chat_stream(
        prompt=payload.prompt, 
        top_k=payload.top_k,
        chat_id=payload.chat_id,
        search_all_files=payload.search_all_files,
        user_id=user_id,
        db_session=db_session
    )

    return StreamingResponse(stream, media_type="text/event-stream")