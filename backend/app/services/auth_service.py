from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.user import User
from app.models.refreshToken import RefreshToken
from app.schemas.auth import RegisterRequest, LoginRequest
from app.core.security import hash_password, verify_password, create_access_token, generate_refresh_token, build_refresh_token_expiry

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

    raw_token, token_hash = generate_refresh_token()
    expires_at = build_refresh_token_expiry()

    refresh_token = RefreshToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=expires_at,
    )
    db_session.add(refresh_token)
    await db_session.commit()

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
        "expires_at": expires_at,
        "raw_refresh_token": raw_token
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
    
    raw_token, token_hash = generate_refresh_token()
    expires_at = build_refresh_token_expiry()

    refresh_token = RefreshToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=expires_at,
    )
    db_session.add(refresh_token)
    await db_session.commit()

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
        "expires_at": expires_at,
        "raw_refresh_token": raw_token
    }