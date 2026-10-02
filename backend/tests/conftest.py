from unittest.mock import patch, MagicMock
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock
from app.main import app
from app.db.session import get_db_connection

@pytest_asyncio.fixture
async def mock_db():
    mock_cursor = AsyncMock()

    mock_cursor_context = AsyncMock()
    mock_cursor_context.__aenter__.return_value = mock_cursor
    mock_cursor_context.__aexit__.return_value = None

    mock_conn = AsyncMock()
    mock_conn.cursor = MagicMock(return_value=mock_cursor_context)

    async def mock_db_override():
        yield mock_conn

    app.dependency_overrides[get_db_connection] = mock_db_override

    yield mock_conn

    app.dependency_overrides.clear()


@pytest.fixture
def mock_embedding():
    with patch("app.services.ingestion_service.embedding_service.generate_embeddings", return_value=[[0.1] * 384]) as mock:
        yield mock


@pytest_asyncio.fixture
async def test_client(mock_db):    
    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=True), 
        base_url="http://test"
    ) as ac:
        yield ac

@pytest.fixture
def mock_pdf_reader():
    mock_page = MagicMock()
    mock_page.extract_text.return_value = "Hello, World!"

    with patch("app.services.document_parser.pypdf.PdfReader") as mock_reader:
        mock_reader.return_value.pages = [mock_page]
        yield mock_reader