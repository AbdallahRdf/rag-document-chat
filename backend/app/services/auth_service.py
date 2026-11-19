from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.user import User
from app.schemas.auth import RegisterRequest
from app.core.security import hash_password, create_access_token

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
    await db_session.commit()

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer"
    }