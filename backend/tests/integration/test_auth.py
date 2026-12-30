import hashlib
from datetime import datetime, timezone, timedelta
from fastapi import Response
import jwt
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import hash_password, generate_refresh_token, build_refresh_token_expiry
from app.models.user import User
from app.models.refreshToken import RefreshToken


async def seed_user_with_refresh_token(
    db_session: AsyncSession,
    *,
    email: str = "ada@example.com",
    first_name: str = "Ada",
    last_name: str = "Lovelace",
    password: str = "StrongPassword123!",
    expires_at: datetime | None = None,
) -> tuple[User, str, str]:
    user = User(
        first_name=first_name,
        last_name=last_name,
        email=email,
        hashed_password=hash_password(password),
    )
    db_session.add(user)
    await db_session.flush()

    raw_token, token_hash = generate_refresh_token()
    db_session.add(
        RefreshToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at if expires_at is not None else build_refresh_token_expiry(),
        )
    )
    await db_session.commit()
    return user, raw_token, token_hash


def set_refresh_cookie(test_client: AsyncClient, raw_token: str) -> None:
    test_client.cookies.clear()
    test_client.cookies.set("refresh_token", raw_token, path="/api/v1/auth")
    

def assert_cookie_cleared(response: Response) -> None:
    set_cookie_header = response.headers.get("set-cookie", "").lower()
    assert "refresh_token=" in set_cookie_header
    assert "max-age=0" in set_cookie_header or "expires=" in set_cookie_header
    assert "path=/api/v1/auth" in set_cookie_header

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

    assert type(data["user"]) is dict
    assert data["user"]["first_name"] == payload["first_name"] 
    assert data["user"]["last_name"] == payload["last_name"] 
    assert data["user"]["email"] == payload["email"] 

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

    assert type(data["user"]) is dict
    assert data["user"]["first_name"] == user.first_name 
    assert data["user"]["last_name"] == user.last_name 
    assert data["user"]["email"] == user.email 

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


# ==========================================
# POST /api/v1/auth/refresh
# ==========================================

async def test_refresh_success(test_client: AsyncClient, db_session: AsyncSession):
    user, initial_raw_token, initial_token_hash = await seed_user_with_refresh_token(db_session=db_session)
    set_refresh_cookie(test_client=test_client, raw_token=initial_raw_token)
    
    response = await test_client.post("/api/v1/auth/refresh")

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

    assert type(data["user"]) is dict
    assert data["user"]["first_name"] == user.first_name 
    assert data["user"]["last_name"] == user.last_name 
    assert data["user"]["email"] == user.email 

    new_raw_token = response.cookies.get("refresh_token")
    assert new_raw_token is not None
    assert len(new_raw_token) > 0
    assert new_raw_token != initial_raw_token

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

    # Old token must be deleted due to rotation
    old_token_result = await db_session.execute(
        select(RefreshToken).where(RefreshToken.token_hash == initial_token_hash)
    )
    assert old_token_result.scalar_one_or_none() is None

    # Only the newly rotated token should exist for this user
    expected_new_hash = hashlib.sha256(new_raw_token.encode("utf-8")).hexdigest()
    token_result = await db_session.execute(
        select(RefreshToken).where(RefreshToken.user_id == user.id)
    )
    stored_tokens = token_result.scalars().all()
    assert len(stored_tokens) == 1

    stored_token = stored_tokens[0]
    assert stored_token.token_hash == expected_new_hash
    assert len(stored_token.token_hash) == 64
    assert stored_token.token_hash != new_raw_token

    expires_at = stored_token.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    assert expires_at > datetime.now(timezone.utc)


async def test_refresh_missing_cookie(test_client: AsyncClient):
    test_client.cookies.clear()
    response = await test_client.post("/api/v1/auth/refresh")

    assert response.status_code == 401
    assert "www-authenticate" in response.headers


async def test_refresh_invalid_token_clears_cookie(test_client: AsyncClient):
    set_refresh_cookie(test_client=test_client, raw_token="nonexistent-token")

    response = await test_client.post("/api/v1/auth/refresh")

    assert response.status_code == 401
    assert_cookie_cleared(response)


async def test_refresh_expired_token_deleted_and_cookie_cleared(test_client: AsyncClient, db_session: AsyncSession):
    expires_at = datetime.now(timezone.utc) - timedelta(minutes=5)
    _, expired_raw_token, expired_token_hash = await seed_user_with_refresh_token(db_session=db_session, expires_at=expires_at)
    set_refresh_cookie(test_client=test_client, raw_token=expired_raw_token)

    response = await test_client.post("/api/v1/auth/refresh")

    assert response.status_code == 401

    result = await db_session.execute(
        select(RefreshToken).where(RefreshToken.token_hash == expired_token_hash)
    )
    assert result.scalar_one_or_none() is None
    assert_cookie_cleared(response)


async def test_refresh_reused_token_rejected(test_client: AsyncClient, db_session: AsyncSession):
    _, initial_raw_token, _ = await seed_user_with_refresh_token(db_session=db_session)
    set_refresh_cookie(test_client=test_client, raw_token=initial_raw_token)
    
    first_response = await test_client.post("/api/v1/auth/refresh")
    assert first_response.status_code == 200

    # Force old token back into the client cookie jar and replay it
    set_refresh_cookie(test_client=test_client, raw_token=initial_raw_token)
    replay_response = await test_client.post("/api/v1/auth/refresh")

    assert replay_response.status_code == 401


# ==========================================
# POST /api/v1/auth/logout
# ==========================================

async def test_logout_success(test_client: AsyncClient, db_session: AsyncSession):
    _, raw_token, token_hash = await seed_user_with_refresh_token(db_session=db_session)
    set_refresh_cookie(test_client=test_client, raw_token=raw_token)
    
    response = await test_client.post("/api/v1/auth/logout")
    assert response.status_code == 204

    result = await db_session.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )
    assert result.scalar_one_or_none() is None
    assert_cookie_cleared(response)


async def test_logout_no_token_success(test_client: AsyncClient):
    test_client.cookies.clear()
    response = await test_client.post("/api/v1/auth/logout")

    assert response.status_code == 204
    assert_cookie_cleared(response)


async def test_logout_invalid_token_clears_cookie(test_client: AsyncClient):
    set_refresh_cookie(test_client=test_client, raw_token="nonexistent-token")
    response = await test_client.post("/api/v1/auth/logout")

    assert response.status_code == 204
    assert_cookie_cleared(response)

