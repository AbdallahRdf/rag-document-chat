from fastapi import HTTPException, status
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from datetime import datetime, timezone

from app.models.user import User
from app.models.refreshToken import RefreshToken
from app.schemas.auth import RegisterRequest, LoginRequest
from app.core.security import hash_password, verify_password, create_access_token, generate_refresh_token, hash_refresh_token, build_refresh_token_expiry


async def _issue_auth_tokens(user_id: uuid.UUID, db_session: AsyncSession) -> dict:
    raw_token, token_hash = generate_refresh_token()
    expires_at = build_refresh_token_expiry()

    refresh_token = RefreshToken(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=expires_at,
    )

    db_session.add(refresh_token)
    await db_session.commit()

    return {
        "access_token": create_access_token(user_id),
        "token_type": "bearer",
        "expires_at": expires_at,
        "raw_refresh_token": raw_token,
    }


def _serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email
    }


async def register(payload: RegisterRequest, db_session: AsyncSession):
    result = await db_session.execute(select(User).where(User.email == payload.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    
    user = User(
        first_name=payload.first_name,
        last_name=payload.last_name,
        email=payload.email,
        hashed_password=hash_password(payload.password),
    )
    db_session.add(user)
    await db_session.flush()

    token_data = await _issue_auth_tokens(user_id=user.id, db_session=db_session)
    return {
        **token_data,
        "user": _serialize_user(user=user)
    }


async def login(payload: LoginRequest, db_session: AsyncSession):
    result = await db_session.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token_data = await _issue_auth_tokens(user_id=user.id, db_session=db_session)
    return {
        **token_data,
        "user": _serialize_user(user=user)
    }


async def refresh(raw_refresh_token: str, db_session: AsyncSession):
    hashed_token = hash_refresh_token(raw_token=raw_refresh_token)
    result = await db_session.execute(select(RefreshToken).where(RefreshToken.token_hash == hashed_token))
    refresh_token = result.scalar_one_or_none()
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    expires_at = refresh_token.expires_at
    aware_expiry = (
        expires_at 
        if expires_at.tzinfo is not None 
        else expires_at.replace(tzinfo=timezone.utc)
    )
    if aware_expiry <= datetime.now(timezone.utc):
        await db_session.delete(refresh_token)
        await db_session.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    await db_session.delete(refresh_token)

    result = await db_session.execute(select(User).where(User.id == refresh_token.user_id))
    user = result.scalar_one_or_none()
    if not user:
        await db_session.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_data = await _issue_auth_tokens(user_id=refresh_token.user_id, db_session=db_session)
    return {
        **token_data,
        "user": _serialize_user(user=user)
    }


async def logout(raw_refresh_token: str, db_session: AsyncSession):
    hashed_token = hash_refresh_token(raw_token=raw_refresh_token)
    await db_session.execute(delete(RefreshToken).where(RefreshToken.token_hash == hashed_token))
    await db_session.commit()