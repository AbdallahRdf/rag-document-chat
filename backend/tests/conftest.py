import pytest
import pytest_asyncio
import uuid
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch, MagicMock
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app import main
from app.core.security import create_access_token
from app.db.session import get_db_session
from app.db.base import Base
from app.models.user import User

import app.models.refreshToken
import app.models.chat
import app.models.message
import app.models.file
import app.models.chunk

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"
MOCK_USER_ID = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

test_session_maker = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session(setup_database):
    async with test_session_maker() as session:
        # Seed the mock user so foreign keys (chat.user_id) pass successfully
        mock_user = User(
            id=MOCK_USER_ID,
            first_name="Test",
            last_name="User",
            email="test@stratum.rag",
            hashed_password="not-a-real-password"
        )
        session.add(mock_user)
        await session.commit()
        
        yield session


@pytest_asyncio.fixture
async def test_client(db_session):   
    async def override_get_db_session():
        yield db_session

    main.app.dependency_overrides[get_db_session] = override_get_db_session

    async with AsyncClient(
        transport=ASGITransport(app=main.app, raise_app_exceptions=True), 
        base_url="http://test"
    ) as ac:
        yield ac

    main.app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def auth_client(test_client: AsyncClient):
    access_token = create_access_token(MOCK_USER_ID)
    test_client.headers["Authorization"] = f"Bearer {access_token}"
    yield test_client


@pytest.fixture
def mock_embedding():
    with patch("app.services.ingestion_service.embedding_service.generate_embeddings", return_value=[[0.1] * 384]) as mock:
        yield mock


@pytest.fixture
def mock_pdf_reader():
    mock_page = MagicMock()
    mock_page.extract_text.return_value = "Hello, World!"

    with patch("app.utils.document_parser.pypdf.PdfReader") as mock_reader:
        mock_reader.return_value.pages = [mock_page]
        yield mock_reader