import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import jwt
import pytest
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.security import create_access_token
from app.models.user import User


@pytest.mark.asyncio
async def test_get_current_user_valid_token():
    user_id = uuid.uuid4()
    expected_user = User(
        id=user_id,
        first_name="Ada",
        last_name="Lovelace",
        email="ada@example.com",
        hashed_password="hashed-password",
    )
    token = create_access_token(user_id)

    mock_db = AsyncMock(spec=AsyncSession)
    mock_db.get.return_value = expected_user

    user = await get_current_user(token=token, db=mock_db)

    assert user == expected_user
    mock_db.get.assert_awaited_once_with(User, user_id)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "bad_token",
    [
        "not-a-jwt",
        jwt.encode(
            {
                "sub": str(uuid.uuid4()),
                "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
            },
            settings.JWT_SECRET,
            algorithm="HS256",
        ),
        jwt.encode(
            {
                "sub": "not-a-valid-uuid",
                "exp": datetime.now(timezone.utc) + timedelta(minutes=15),
            },
            settings.JWT_SECRET,
            algorithm="HS256",
        ),
    ],
)
async def test_get_current_user_invalid_or_malformed_token_raises_401(bad_token: str):
    mock_db = AsyncMock(spec=AsyncSession)

    with pytest.raises(HTTPException) as exc_info:
        await get_current_user(token=bad_token, db=mock_db)

    assert exc_info.value.status_code == 401
    assert exc_info.value.headers == {"WWW-Authenticate": "Bearer"}
    mock_db.get.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_current_user_missing_db_user_raises_401():
    token = create_access_token(uuid.uuid4())
    mock_db = AsyncMock(spec=AsyncSession)
    mock_db.get.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        await get_current_user(token=token, db=mock_db)

    assert exc_info.value.status_code == 401
    assert exc_info.value.headers == {"WWW-Authenticate": "Bearer"}