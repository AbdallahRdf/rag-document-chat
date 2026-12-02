import uuid
import json
import pytest
from unittest.mock import patch
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.message import Message
from app.models.chat import Chat
from app.models.file import File

@pytest.fixture
def mock_llm_generate_answer():
    with patch("app.services.chat_service.llm.generate_answer") as mock:
        mock.return_value = {
            "content": "This is a mocked AI response.",
            "model": "test-model"
        }
        yield mock

# ==========================================
# POST /api/v1/chats
# ==========================================

async def test_chat_new_chat_success(auth_client: AsyncClient, db_session: AsyncSession, mock_llm_generate_answer):
    response = await auth_client.post(
        f"/api/v1/chats",
        json={"prompt": "What is RabbitMQ"}
    )

    assert response.status_code == 200
    data = response.json()
    chat_id = uuid.UUID(data["chat_id"])
    
    chat_result = await db_session.execute(select(Chat).where(Chat.id == chat_id))
    chat = chat_result.scalar_one_or_none()
    assert chat is not None
    assert chat.title == "New Chat"

    msg_result = await db_session.execute(
        select(Message).where(Message.chat_id == chat_id).order_by(Message.created_at.asc())
    )
    messages = msg_result.scalars().all()
    
    assert len(messages) == 2
    assert messages[0].role == "user"
    assert messages[0].content == "What is RabbitMQ"
    
    assert messages[1].role == "assistant"
    assert messages[1].content == "This is a mocked AI response."


async def test_chat_existing_chat_appends_history_success(auth_client: AsyncClient, db_session: AsyncSession, mock_llm_generate_answer):
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    chat = Chat(user_id=user_id, title="New Chat")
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

    response = await auth_client.post(
        f"/api/v1/chats",
        json={
            "prompt": "What is RabbitMQ",
            "chat_id": str(chat.id)
        }
    )

    assert response.status_code == 200
    data = response.json()
    chat_id = uuid.UUID(data["chat_id"])
    assert chat_id == chat.id

    msg_result = await db_session.execute(
        select(Message).where(Message.chat_id == chat.id).order_by(Message.created_at.asc())
    )
    messages = msg_result.scalars().all()
    
    assert len(messages) == 4
    assert messages[2].role == "user"
    assert messages[2].content == "What is RabbitMQ"
    
    assert messages[3].role == "assistant"
    assert messages[3].content == "This is a mocked AI response."


@patch("app.services.chat_service.search_similar_chunks")
async def test_chat_with_uploaded_file_includes_sources_success(
    mock_search_chunks,
    auth_client: AsyncClient,
    db_session: AsyncSession,
    mock_embedding,
    mock_llm_generate_answer
):
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    chat = Chat(user_id=user_id, title="New Chat")
    db_session.add(chat)
    await db_session.flush()

    file = File(
        user_id=user_id, 
        chat_id=chat.id, 
        filename="test.txt", 
        file_path="./storage/uploads/test.txt", 
        file_size=2048
    )
    db_session.add(file)
    await db_session.commit()

    mock_search_chunks.return_value = [
        {
            "content": "RabbitMQ is an open-source message broker software.",
            "file_id": str(file.id),
            "filename": "test.txt"
        }
    ]

    response = await auth_client.post(
        "/api/v1/chats",
        json={
            "prompt": "What is RabbitMQ",
            "chat_id": str(chat.id),
            "search_all_files": False,
            "top_k": 3
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert uuid.UUID(data["chat_id"]) == chat.id
    assert len(data["sources"]) == 1
    assert data["sources"][0]["content"] == "RabbitMQ is an open-source message broker software."

    msg_result = await db_session.execute(
        select(Message).where(Message.chat_id == chat.id)
    )
    messages = msg_result.scalars().all()
    
    assert len(messages) == 2
    assert messages[0].role == "user"
    assert messages[0].content == "What is RabbitMQ"
    
    assert messages[1].role == "assistant"
    assert messages[1].content == "This is a mocked AI response."


async def test_chat_llm_failure_triggers_database_rollback(auth_client: AsyncClient,db_session: AsyncSession, mock_llm_generate_answer):
    # Force the mock LLM to raise an unexpected runtime error instead of returning data
    mock_llm_generate_answer.side_effect = RuntimeError("LLM API down")

    with pytest.raises(RuntimeError, match="LLM API down"):
        await auth_client.post(
            "/api/v1/chats",
            json={"prompt": "This request should fail and trigger a rollback"}
        )

    msg_result = await db_session.execute(select(Message))
    messages = msg_result.scalars().all()
    
    assert len(messages) == 0


async def test_chat_no_access_token_fails(test_client: AsyncClient):
    response = await test_client.post(
        f"/api/v1/chats",
        json={"prompt": "What is RabbitMQ"}
    )

    assert response.status_code == 401
    

# ==========================================
# POST /api/v1/chats/stream
# ==========================================

@patch("app.services.chat_service.llm.generate_streaming_answer")
async def test_chat_stream_success(mock_stream_answer, auth_client: AsyncClient):
    # Yield JSON strings (or bytes) matching the endpoint's serialization format
    async def fake_stream_generator(*args, **kwargs):
        yield json.dumps({"content": "Hello ", "model": "test-model"}) + "\n"
        yield json.dumps({"content": "World!", "model": "test-model"}) + "\n"

    mock_stream_answer.return_value = fake_stream_generator()

    async with auth_client.stream(
        "POST", 
        "/api/v1/chats/stream", 
        json={"prompt": "Stream test"}
    ) as response:
        assert response.status_code == 200
        
        response_body = ""
        async for chunk in response.aiter_text():
            response_body += chunk

        assert "Hello" in response_body
        assert "World!" in response_body


async def test_chat_stream_no_access_token_fails(test_client: AsyncClient):
    async with test_client.stream(
        "POST", 
        "/api/v1/chats/stream", 
        json={"prompt": "Stream test"}
    ) as response:
        assert response.status_code == 401


# ==========================================
# POST /api/v1/chats/{chat_id}/title/generate
# ==========================================

@patch("app.services.chat_service.llm.generate_chat_title")
async def test_chat_title_success(mock_llm_generate_chat_title, auth_client: AsyncClient, db_session: AsyncSession):
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    chat = Chat(user_id=user_id, title="New Chat")
    db_session.add(chat)
    await db_session.flush()
    
    msg = Message(chat_id=chat.id, role="user", content="Explain quantum computing")
    db_session.add(msg)
    await db_session.commit()
    await db_session.refresh(chat)

    mock_llm_generate_chat_title.return_value = {"title": "Quantum Computing 101"}

    response = await auth_client.post(f"/api/v1/chats/{chat.id}/title/generate")

    assert response.status_code == 200
    assert response.json()["title"] == "Quantum Computing 101"


async def test_chat_title_no_access_token_fails(test_client: AsyncClient):
    response = await test_client.post(f"/api/v1/chats/{uuid.uuid4()}/title/generate")
    assert response.status_code == 401


async def test_chat_title_chat_not_found_or_forbidden_raises_404(auth_client: AsyncClient):
    response = await auth_client.post(f"/api/v1/chats/{uuid.uuid4()}/title/generate")

    assert response.status_code == 404
    assert response.json()["detail"] == "Chat not found or unauthorized"


async def test_chat_title_no_messages_returns_default_title(auth_client: AsyncClient, db_session: AsyncSession):
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    chat = Chat(user_id=user_id, title="New Chat")
    db_session.add(chat)
    await db_session.commit()

    response = await auth_client.post(f"/api/v1/chats/{chat.id}/title/generate")

    assert response.status_code == 200
    assert response.json()["title"] == "New Chat"

