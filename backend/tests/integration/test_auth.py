import hashlib
from datetime import datetime, timezone

import jwt
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import hash_password
from app.models.user import User
from app.models.refreshToken import RefreshToken

# ==========================================
# POST /api/v1/auth/register
# ==========================================

async def test_register_success(test_client: AsyncClient, db_session: AsyncSession):
    payload = {
        "first_name": "Ada",
        "last_name": "Lovelace",
        "email": "ada@example.com",
        "password": "StrongPassword123!",
        "password_confirmation": "StrongPassword123!",
    }

    response = await test_client.post("/api/v1/auth/register", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

    raw_refresh_token = response.cookies.get("refresh_token")
    assert raw_refresh_token is not None
    assert len(raw_refresh_token) > 0

    set_cookie_header = response.headers.get("set-cookie", "").lower()
    assert "httponly" in set_cookie_header
    assert "path=/api/v1/auth" in set_cookie_header

    decoded = jwt.decode(
        data["access_token"],
        settings.JWT_SECRET,
        algorithms=["HS256"],
    )
    assert "sub" in decoded

    result = await db_session.execute(select(User).where(User.email == "ada@example.com"))
    user = result.scalar_one_or_none()
    assert user is not None
    assert str(user.id) == decoded["sub"]
    assert user.first_name == "Ada"
    assert user.last_name == "Lovelace"
    assert user.hashed_password != "StrongPassword123!"

    expected_hash = hashlib.sha256(raw_refresh_token.encode("utf-8")).hexdigest()
    token_result = await db_session.execute(
        select(RefreshToken).where(RefreshToken.user_id == user.id)
    )
    stored_tokens = token_result.scalars().all()
    assert len(stored_tokens) == 1

    stored_token = stored_tokens[0]
    assert stored_token.token_hash == expected_hash
    assert len(stored_token.token_hash) == 64
    assert stored_token.token_hash != raw_refresh_token

    expires_at = stored_token.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    assert expires_at > datetime.now(timezone.utc)


async def test_register_missing_body_returns_422(test_client: AsyncClient):
    response = await test_client.post("/api/v1/auth/register", json={})
    assert response.status_code == 422


async def test_register_duplicate_email_returns_400(test_client: AsyncClient):
    payload = {
        "first_name": "Ada",
        "last_name": "Lovelace",
        "email": "ada@example.com",
        "password": "StrongPassword123!",
        "password_confirmation": "StrongPassword123!",
    }

    first_response = await test_client.post("/api/v1/auth/register", json=payload)
    assert first_response.status_code == 201

    second_response = await test_client.post("/api/v1/auth/register", json=payload)
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Email already registered"


async def test_register_password_mismatch_returns_422(test_client: AsyncClient):
    payload = {
        "first_name": "Ada",
        "last_name": "Lovelace",
        "email": "ada2@example.com",
        "password": "StrongPassword123!",
        "password_confirmation": "DifferentPassword123!",
    }

    response = await test_client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 422


# ==========================================
# POST /api/v1/auth/login
# ==========================================


async def test_login_success(test_client: AsyncClient, db_session: AsyncSession):
    password = "StrongPassword123!"
    user = User(
        first_name="Ada",
        last_name="Lovelace",
        email="ada@example.com",
        hashed_password=hash_password(password=password),
    )
    db_session.add(user)
    await db_session.commit()

    payload = {
        "email": user.email,
        "password": password
    }
    response = await test_client.post("/api/v1/auth/login", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

    raw_refresh_token = response.cookies.get("refresh_token")
    assert raw_refresh_token is not None
    assert len(raw_refresh_token) > 0

    set_cookie_header = response.headers.get("set-cookie", "").lower()
    assert "httponly" in set_cookie_header
    assert "path=/api/v1/auth" in set_cookie_header

    decoded = jwt.decode(
        data["access_token"],
        settings.JWT_SECRET,
        algorithms=["HS256"],
    )
    assert "sub" in decoded
    assert str(user.id) == decoded["sub"]

    expected_hash = hashlib.sha256(raw_refresh_token.encode("utf-8")).hexdigest()
    token_result = await db_session.execute(
        select(RefreshToken).where(RefreshToken.user_id == user.id)
    )
    stored_tokens = token_result.scalars().all()
    assert len(stored_tokens) == 1

    stored_token = stored_tokens[0]
    assert stored_token.token_hash == expected_hash
    assert len(stored_token.token_hash) == 64
    assert stored_token.token_hash != raw_refresh_token

    expires_at = stored_token.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    assert expires_at > datetime.now(timezone.utc)


async def test_login_missing_body_returns_422(test_client: AsyncClient):
    response = await test_client.post("/api/v1/auth/login", json={})
    assert response.status_code == 422


async def test_login_non_existing_email_returns_401(test_client: AsyncClient):
    payload = {
        "email": "ada@example.com",
        "password": "StrongPassword123!"
    }
    response = await test_client.post("/api/v1/auth/login", json=payload)
    assert response.status_code == 401


async def test_login_wrong_password_returns_401(test_client: AsyncClient, db_session: AsyncSession):
    user = User(
        first_name="Ada",
        last_name="Lovelace",
        email="ada@example.com",
        hashed_password=hash_password(password="StrongPassword123!"),
    )
    db_session.add(user)
    await db_session.commit()

    payload = {
        "email": user.email,
        "password": "worng_password"
    }
    response = await test_client.post("/api/v1/auth/login", json=payload)

    assert response.status_code == 401

