from fastapi import APIRouter, Depends
import psycopg
from app.services.chat_service import process_chat_query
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