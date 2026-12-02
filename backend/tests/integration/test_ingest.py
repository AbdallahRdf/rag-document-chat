from httpx import AsyncClient

# ==========================================
# POST /api/v1/ingest
# ==========================================

async def test_ingest_txt_file_success(auth_client: AsyncClient, mock_embedding):
    file_payload = {
        "file": ("test_doc.txt", b"This is a test document content for RAG ingestion.", "text/plain")
    }
    response = await auth_client.post("/api/v1/ingest", files=file_payload)
    assert response.status_code == 200


async def test_ingest_md_file_success(auth_client: AsyncClient, mock_embedding):
    file_payload = {
        "file": ("test_doc.md", b"This is a test document content for RAG ingestion.", "text/markdown")
    }
    response = await auth_client.post("/api/v1/ingest", files=file_payload)
    assert response.status_code == 200


async def test_ingest_pdf_file_success(auth_client: AsyncClient, mock_embedding, mock_pdf_reader):
    file_payload = {
        "file": ("test_doc.pdf", b"This is a test document content for RAG ingestion.", "application/pdf")
    }
    response = await auth_client.post("/api/v1/ingest", files=file_payload)
    assert response.status_code == 200


async def test_ingest_empty_file_fails(auth_client: AsyncClient):
    response = await auth_client.post("/api/v1/ingest", files={})
    assert response.status_code == 422


async def test_ingest_unsupported_file_format_fails(auth_client: AsyncClient):
    file_payload = {
        "file": ("test_doc.jpg", b"This is a test document content for RAG ingestion.", "image/jpg")
    }
    response = await auth_client.post("/api/v1/ingest", files=file_payload)
    assert response.status_code == 415


async def test_ingest_rejects_file_exceeding_max_size(auth_client: AsyncClient):
    MAX_FILE_SIZE = 11 * 1024 * 1024  # 11 MB, Max is 10MB
    file_content = "w" * MAX_FILE_SIZE
    file_payload = {
        "file": ("test_doc.txt", file_content.encode(), "text/plain")
    }
    response = await auth_client.post("/api/v1/ingest", files=file_payload)
    assert response.status_code == 413


async def test_ingest_no_access_token_fails(test_client: AsyncClient):
    file_payload = {
        "file": ("test_doc.pdf", b"This is a test document content for RAG ingestion.", "application/pdf")
    }
    response = await test_client.post("/api/v1/ingest", files=file_payload)
    assert response.status_code == 401
