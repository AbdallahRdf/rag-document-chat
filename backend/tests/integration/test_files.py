from pathlib import Path
import uuid
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.file import File

# ==========================================
# GET /api/v1/files (List Files)
# ==========================================

async def test_get_files_pagination_success(auth_client: AsyncClient, db_session: AsyncSession):
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    file1 = File(user_id=user_id, filename="file1.txt", file_path="./storage/uploads/file1.txt", file_size=34223)
    file2 = File(user_id=user_id, filename="file2.txt", file_path="./storage/uploads/file2.txt", file_size=34223)
    db_session.add_all([file1, file2])
    await db_session.commit()

    response = await auth_client.get("/api/v1/files?limit=10")

    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    assert data["items"][0]["filename"] == "file2.txt"  # Most recent first


async def test_get_files_invalid_cursor_fails(auth_client: AsyncClient):
    response = await auth_client.get("/api/v1/files?cursor=invalid_base64_string!")

    assert response.status_code == 400
    assert "Invalid pagination cursor format" in response.json()["detail"]


async def test_get_files_no_access_token_fails(test_client: AsyncClient):
    response = await test_client.get("/api/v1/files?cursor=invalid_base64_string!")
    assert response.status_code == 401


# ==========================================
# GET /api/v1/files/{file_id}/download (Downlaod Files)
# ==========================================

async def test_download_file_success(auth_client: AsyncClient, db_session: AsyncSession, tmp_path: Path):
    # Create a physical dummy file in an isolated temporary directory
    dummy_file = tmp_path / "test_document.txt"
    dummy_content = b"Hello, this is a test file content for download validation."
    dummy_file.write_bytes(dummy_content)

    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    file_record = File(
        user_id=user_id,
        filename="test_document.txt",
        file_path=str(dummy_file),
        file_size=len(dummy_content)
    )
    db_session.add(file_record)
    await db_session.commit()

    response = await auth_client.get(f"/api/v1/files/{file_record.id}/download")

    assert response.status_code == 200
    assert response.content == dummy_content
    
    content_disposition = response.headers.get("content-disposition", "")
    assert "attachment" in content_disposition
    assert "test_document.txt" in content_disposition


async def test_download_file_missing_from_disk_raises_404(auth_client: AsyncClient, db_session: AsyncSession):
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    file_record = File(
        user_id=user_id,
        filename="test_document.txt",
        file_path="./storage/uploads/file1.txt",
        file_size=2048
    )
    db_session.add(file_record)
    await db_session.commit()

    response = await auth_client.get(f"/api/v1/files/{file_record.id}/download")

    assert response.status_code == 404


async def test_download_file_not_found_raises_404(auth_client: AsyncClient):
    response = await auth_client.get(f"/api/v1/files/{uuid.uuid4()}/download")
    assert response.status_code == 404


async def test_download_file_no_access_token_fails(test_client: AsyncClient):
    response = await test_client.get(f"/api/v1/files/{uuid.uuid4()}/download")
    assert response.status_code == 401


# ==========================================
# DELETE /api/v1/files/{file_id} (Delete a File)
# ==========================================

async def test_delete_file_success(auth_client: AsyncClient, db_session: AsyncSession, tmp_path: Path):
    dummy_file = tmp_path / "test_document.txt"
    dummy_content = b"Hello, this is a test file content."
    dummy_file.write_bytes(dummy_content)

    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    file_record = File(
        user_id=user_id,
        filename="test_document.txt",
        file_path=str(dummy_file),
        file_size=len(dummy_content)
    )
    db_session.add(file_record)
    await db_session.commit()

    response = await auth_client.delete(f"/api/v1/files/{file_record.id}")

    assert response.status_code == 204
    
    assert not dummy_file.exists()

    file_result = await db_session.execute(select(File).where(File.id == file_record.id))
    chat = file_result.scalar_one_or_none()
    assert chat is None


async def test_delete_file_missing_from_disk_success(auth_client: AsyncClient, db_session: AsyncSession, tmp_path: Path):
    user_id = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")
    file_record = File(
        user_id=user_id,
        filename="test_document.txt",
        file_path="./storage/uploads/file1.txt",
        file_size=2048
    )
    db_session.add(file_record)
    await db_session.commit()

    response = await auth_client.delete(f"/api/v1/files/{file_record.id}")

    assert response.status_code == 204
    
    file_result = await db_session.execute(select(File).where(File.id == file_record.id))
    chat = file_result.scalar_one_or_none()
    assert chat is None


async def test_delete_file_not_found_raises_404(auth_client: AsyncClient):
    response = await auth_client.delete(f"/api/v1/files/{uuid.uuid4()}")
    assert response.status_code == 404


async def test_delete_file_no_access_token_fails(test_client: AsyncClient):
    response = await test_client.delete(f"/api/v1/files/{uuid.uuid4()}")
    assert response.status_code == 401
