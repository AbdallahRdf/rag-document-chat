import uuid
from fastapi import APIRouter, HTTPException, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.services import chat_service
from app.schemas.chat import ChatResponse, ChatsPageResponse, ChatMessagesPageResponse, ChatTitleRequest
from app.db.session import get_db_session

router = APIRouter()


@router.get("/chats", response_model=ChatsPageResponse)
async def get_chats(
    limit: int = Query(default=24, ge=1, le=100),
    cursor: str | None = None,
    db_session: AsyncSession = Depends(get_db_session)
):
    # mock user
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    return await chat_service.get_chats(user_id, limit, cursor, db_session)


@router.get("/chats/{chat_id}/messages", response_model=ChatMessagesPageResponse)
async def get_chat_messages(
    chat_id: uuid.UUID,
    limit: int = Query(default=20, ge=1, le=100),
    cursor: str | None = None,
    db_session: AsyncSession = Depends(get_db_session)
):
    # mock user
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    return await chat_service.get_chat_messages(chat_id, user_id, limit, cursor, db_session)


@router.patch("/chats/{chat_id}/title", response_model=ChatResponse)
async def update_chat_title(chat_id: uuid.UUID, payload: ChatTitleRequest, db_session: AsyncSession = Depends(get_db_session)):
    # mock user
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    return await chat_service.update_chat_title(chat_id, user_id, payload.title, db_session)


@router.delete("/chats/{chat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat(chat_id: uuid.UUID, db_session: AsyncSession = Depends(get_db_session)):
    # mock user
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    row_deleted = await chat_service.delete_chat(chat_id, user_id, db_session)
    if not row_deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")