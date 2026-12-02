import uuid
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.chat import Chat
from app.models.message import Message

# ==========================================
# GET /api/v1/chats (List Chats)
# ==========================================

async def test_get_chats_pagination_success(auth_client: AsyncClient, db_session: AsyncSession):
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    chat1 = Chat(user_id=user_id, title="Chat One")
    chat2 = Chat(user_id=user_id, title="Chat Two")
    db_session.add_all([chat1, chat2])
    await db_session.commit()

    response = await auth_client.get("/api/v1/chats?limit=10")

    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    assert data["items"][0]["title"] == "Chat Two"  # Most recent first


async def test_get_chats_no_access_token_fails(test_client: AsyncClient):
    response = await test_client.get("/api/v1/chats?limit=10")
    assert response.status_code == 401


async def test_get_chats_invalid_cursor_fails(auth_client: AsyncClient):
    response = await auth_client.get("/api/v1/chats?cursor=invalid_base64_string!")

    assert response.status_code == 400
    assert "Invalid pagination cursor format" in response.json()["detail"]


# ==========================================
# GET /api/v1/chats/{chat_id}/messages
# ==========================================

async def test_get_chat_messages_success_pagination(auth_client: AsyncClient, db_session: AsyncSession):
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    chat = Chat(user_id=user_id, title="Chat One")
    db_session.add(chat)
    await db_session.flush()

    message1 = Message(
        content="question?", 
        role="user", 
        chat_id=chat.id
    )
    message2 = Message(
        content="response!", 
        role="assistant", 
        chat_id=chat.id
    )
    
    db_session.add_all([message1, message2])
    await db_session.commit()

    response = await auth_client.get(f"/api/v1/chats/{chat.id}/messages")

    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    assert data["items"][0]["role"] == "assistant"  # Most recent first


async def test_get_chat_messages_no_access_token_fails(test_client: AsyncClient):
    response = await test_client.get(f"/api/v1/chats/{uuid.uuid4()}/messages")
    assert response.status_code == 401


async def test_get_chat_messages_ownership_forbidden(auth_client: AsyncClient):
    fake_chat_id = uuid.uuid4()
    response = await auth_client.get(f"/api/v1/chats/{fake_chat_id}/messages")

    assert response.status_code == 403
    assert "Chat not found or access denied" in response.json()["detail"]


async def test_get_chat_messages_invalid_cursor_fails(auth_client: AsyncClient, db_session: AsyncSession):
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    chat = Chat(user_id=user_id, title="Chat One")
    db_session.add(chat)
    await db_session.commit()

    response = await auth_client.get(f"/api/v1/chats/{chat.id}/messages?cursor=invalid_base64_string!")

    assert response.status_code == 400
    assert "Invalid pagination cursor format" in response.json()["detail"]


# ==========================================
# PATCH /api/v1/chats/{chat_id}/title
# ==========================================

async def test_update_chat_title_success(auth_client: AsyncClient, db_session: AsyncSession):
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    chat = Chat(user_id=user_id, title="Old Title")
    db_session.add(chat)
    await db_session.commit()
    await db_session.refresh(chat)

    response = await auth_client.patch(
        f"/api/v1/chats/{chat.id}/title",
        json={"title": "New Updated Title"}
    )

    assert response.status_code == 200
    assert response.json()["title"] == "New Updated Title"


async def test_update_chat_title_no_access_token_fails(test_client: AsyncClient):
    response = await test_client.patch(
        f"/api/v1/chats/{uuid.uuid4()}/title",
        json={"title": "New Updated Title"}
    )

    assert response.status_code == 401


# ==========================================
# DELETE /api/v1/chats/{chat_id}
# ==========================================

async def test_delete_chat_success(auth_client: AsyncClient, db_session: AsyncSession):
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    chat = Chat(user_id=user_id, title="To Be Deleted")
    db_session.add(chat)
    await db_session.commit()
    await db_session.refresh(chat)

    response = await auth_client.delete(f"/api/v1/chats/{chat.id}")
    assert response.status_code == 204

    chat_result = await db_session.execute(select(Chat).where(Chat.id == chat.id))
    chat = chat_result.scalar_one_or_none()
    assert chat is None


async def test_delete_chat_not_found(auth_client: AsyncClient, db_session: AsyncSession):
    response_not_found = await auth_client.delete(f"/api/v1/chats/{uuid.uuid4()}")
    assert response_not_found.status_code == 404


async def test_delete_chat_no_access_token_fails(test_client: AsyncClient):
    response_not_found = await test_client.delete(f"/api/v1/chats/{uuid.uuid4()}")
    assert response_not_found.status_code == 401

