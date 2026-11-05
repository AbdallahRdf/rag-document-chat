import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.chat_service import process_chat_query, process_chat_stream
from app.schemas.chat import ChatTitleResponse
from app.db.session import get_db_session

router = APIRouter()


@router.get("/chats")
async def get_chats(db_session: AsyncSession = Depends(get_db_session)):
    pass


@router.get("/chats/{chat_id}")
async def get_chat(chat_id: str, db_session: AsyncSession = Depends(get_db_session)):
    pass


@router.patch("/chats/{chat_id}/title", response_model=ChatTitleResponse)
async def update_chat(chat_id: str, db_session: AsyncSession = Depends(get_db_session)):
    pass


@router.delete("/chats/{chat_id}")
async def delete_chat(chat_id: str, db_session: AsyncSession = Depends(get_db_session)):
    pass