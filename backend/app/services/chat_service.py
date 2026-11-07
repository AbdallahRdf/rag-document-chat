import uuid
import json
from fastapi import HTTPException
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func, desc

from app.core.config import settings
from app.services.vector_store import search_similar_chunks
from app.services import llm
from app.core.ml import embedding_service
from app.models.file import File
from app.models.chat import Chat
from app.models.message import Message
from app.utils.pagination import encode_cursor, decode_cursor


async def process_chat_query(
    prompt: str, 
    top_k: int, 
    chat_id: uuid.UUID, 
    search_all_files: bool,
    user_id: uuid.UUID,
    db_session: AsyncSession,
) -> dict:
    try:
        if not chat_id:
            new_chat = Chat(user_id=user_id, title="New Chat")
            db_session.add(new_chat)
            await db_session.flush()
            chat_id = new_chat.id
        else:
            update_stmt = (
                update(Chat)
                .where(Chat.id == chat_id)
                .where(Chat.user_id == user_id)
                .values(last_activity_at=func.now())
            )
            await db_session.execute(update_stmt)
        
        file_stmt = select(File.id).where(File.user_id == user_id)
        if not search_all_files:
            file_stmt = file_stmt.where(File.chat_id == chat_id)
        file_result = await db_session.execute(file_stmt)
        file_ids = list(file_result.scalars().all())

        history_stmt = (
            select(Message)
            .where(Message.chat_id == chat_id)
            .order_by(Message.created_at.desc())
            .limit(20)
        )
        history_result = await db_session.execute(history_stmt)
        messages = list(history_result.scalars().all())[::-1]

        context_chunks = []
        sources_metadata = []
        if file_ids:
            # Only generate embeddings and search vector store if files actually exist in scope
            embeddings = await run_in_threadpool(embedding_service.generate_embeddings, prompt)
            sources_metadata = await search_similar_chunks(db_session, embeddings, file_ids, top_k)

            context_chunks = [s["content"] for s in sources_metadata]

        llm_response = await llm.generate_answer(prompt=prompt, context_chunks=context_chunks, messages=messages)
        answer_content = llm_response["content"]

        user_msg = Message(content=prompt, role="user", chat_id=chat_id)
        assistant_msg = Message(content=answer_content, role="assistant", chat_id=chat_id)
        db_session.add_all([user_msg, assistant_msg])

        await db_session.commit()
        
        return {
            "chat_id": str(chat_id),
            "answer": answer_content,
            "model": llm_response["model"],
            "sources": sources_metadata
        }
    except Exception:
        await db_session.rollback()
        raise


async def process_chat_stream(
    prompt: str, 
    top_k: int, 
    chat_id: uuid.UUID, 
    search_all_files: bool,
    user_id: uuid.UUID,
    db_session: AsyncSession,
):
    try:
        if not chat_id:
            new_chat = Chat(user_id=user_id, title="New Chat")
            db_session.add(new_chat)
            await db_session.flush()
            chat_id = new_chat.id
        else:
            update_stmt = (
                update(Chat)
                .where(Chat.id == chat_id)
                .where(Chat.user_id == user_id)
                .values(last_activity_at=func.now())
            )
            await db_session.execute(update_stmt)
            
        file_stmt = select(File.id).where(File.user_id == user_id)
        if not search_all_files:
            file_stmt = file_stmt.where(File.chat_id == chat_id)
        file_result = await db_session.execute(file_stmt)
        file_ids = list(file_result.scalars().all())

        history_stmt = (
            select(Message)
            .where(Message.chat_id == chat_id)
            .order_by(Message.created_at.desc())
            .limit(20)
        )
        history_result = await db_session.execute(history_stmt)
        messages = list(history_result.scalars().all())[::-1]

        context_chunks = []
        sources_metadata = []
        if file_ids:
            embeddings = await run_in_threadpool(embedding_service.generate_embeddings, prompt)
            sources_metadata = await search_similar_chunks(db_session, embeddings, file_ids, top_k)

            context_chunks = [s["content"] for s in sources_metadata]


        metadata_payload = json.dumps({
            "type": "metadata",
            "chat_id": str(chat_id),
            "sources": sources_metadata,
            "model": settings.LLM_MODEL_NAME
        })
        yield f"data: {metadata_payload}\n\n"

        full_response_content = []
        stream = llm.generate_streaming_answer(
            prompt=prompt,
            context_chunks=context_chunks,
            messages=messages,
            accumulated_chunks=full_response_content
        )

        async for chunk in stream:
            yield chunk

        answer_content = "".join(full_response_content)

        user_msg = Message(content=prompt, role="user", chat_id=chat_id)
        assistant_msg = Message(content=answer_content, role="assistant", chat_id=chat_id)
        db_session.add_all([user_msg, assistant_msg])

        await db_session.commit()
    except Exception:
        await db_session.rollback()
        raise


async def generate_chat_title(chat_id: uuid.UUID, user_id: uuid.UUID, db_session: AsyncSession) -> str:
    try:
        chat_check = await db_session.execute(
            select(Chat.id).where(Chat.id == chat_id).where(Chat.user_id == user_id)
        )
        if not chat_check.scalar_one_or_none():
            raise HTTPException(status_code=404, dtype="detail", detail="Chat not found or unauthorized")
        
        stmt = (
            select(Message.content)
            .where(Message.chat_id == chat_id)
            .where(Message.role == "user")
            .order_by(Message.created_at.asc())
            .limit(1)
        )
        result = await db_session.execute(stmt)
        first_message = result.scalar_one_or_none()

        if not first_message:
            return "New Chat"
        
        llm_response = await llm.generate_chat_title(first_message)        
        new_title = llm_response["title"]

        update_stmt = (
            update(Chat)
            .where(Chat.id == chat_id)
            .where(Chat.user_id == user_id)
            .values(title=new_title)
        )
        await db_session.execute(update_stmt)
        await db_session.commit()
        
        return new_title
    
    except HTTPException:
        raise    
    except Exception:
        await db_session.rollback()
        raise


async def get_chats(user_id: uuid.UUID, limit: int, cursor: str | None, db_session: AsyncSession):
    stmt = (
        select(Chat)
        .where(Chat.user_id == user_id)
        .order_by(desc(Chat.last_activity_at), desc(Chat.id))
        .limit(limit + 1)
    )

    if cursor:
        try:
            cursor_time, cursor_id = decode_cursor(cursor)
            stmt = stmt.where(
                (Chat.last_activity_at < cursor_time) |
                ((Chat.last_activity_at == cursor_time) & (Chat.id < cursor_id))
            )
        except Exception as e:
            raise HTTPException(
                status_code=400, 
                detail="Invalid pagination cursor format"
            ) from e

    result = await db_session.execute(stmt)
    chats = result.scalars().all()

    next_cursor = None
    if len(chats) > limit:
        chats = chats[:limit] 
        last_chat = chats[-1]
        next_cursor = encode_cursor(last_chat.last_activity_at, last_chat.id)

    return {
        "items": chats,
        "next_cursor": next_cursor
    }


async def get_chat_messages(chat_id: uuid.UUID, user_id: uuid.UUID, limit: int, cursor: str | None, db_session: AsyncSession):
    chat_check = await db_session.execute(
        select(Chat.id).where(Chat.id == chat_id).where(Chat.user_id == user_id)
    )
    if not chat_check.scalar_one_or_none():
        raise HTTPException(
            status_code=403, 
            detail="Chat not found or access denied"
        )
    
    stmt = (
        select(Message)
        .where(Message.chat_id == chat_id)
        .order_by(desc(Message.created_at), desc(Message.id))
        .limit(limit + 1)
    )

    if cursor:
        try:
            cursor_time, cursor_id = decode_cursor(cursor)
            stmt = stmt.where(
                (Message.created_at < cursor_time) |
                ((Message.created_at == cursor_time) & (Message.id < cursor_id))
            )
        except Exception as e:
            raise HTTPException(
                status_code=400, 
                detail="Invalid pagination cursor format"
            ) from e

    result = await db_session.execute(stmt)
    messages = result.scalars().all()

    next_cursor = None
    if len(messages) > limit:
        messages = messages[:limit] 
        last_message = messages[-1]
        next_cursor = encode_cursor(last_message.created_at, last_message.id)

    return {
        "items": messages,
        "next_cursor": next_cursor
    }


async def update_chat_title(chat_id: uuid.UUID, user_id: uuid.UUID, title: str, db_session: AsyncSession) -> Chat | None:
    update_stmt = (
        update(Chat)
        .where(Chat.id == chat_id)
        .where(Chat.user_id == user_id)
        .values(title=title)
        .returning(Chat)
    )
    result = await db_session.execute(update_stmt)
    await db_session.commit()
    
    return result.scalar_one_or_none()


async def delete_chat(chat_id: uuid.UUID, user_id: uuid.UUID, db_session: AsyncSession) -> bool:
    result = await db_session.execute(
        delete(Chat)
        .where(Chat.id == chat_id)
        .where(Chat.user_id == user_id)
    )
    await db_session.commit()
    return result.rowcount > 0