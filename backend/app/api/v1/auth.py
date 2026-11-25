from fastapi import APIRouter, Response, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from app.services import auth_service
from app.schemas.auth import RegisterRequest, RegisterResponse, LoginRequest, LoginResponse
from app.db.session import get_db_session
from app.core.config import settings

router = APIRouter()

@router.post("/auth/login", response_model=LoginResponse)
async def login(payload: LoginRequest, db_session: AsyncSession = Depends(get_db_session)):
    return await auth_service.login(payload=payload, db_session=db_session)


@router.post("/auth/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, response: Response, db_session: AsyncSession = Depends(get_db_session)):
    register_response = await auth_service.register(payload=payload, db_session=db_session)

    max_age_seconds = int((register_response["expires_at"] - datetime.now(timezone.utc)).total_seconds())

    response.set_cookie(
        key="refresh_token",
        value=register_response["raw_refresh_token"],
        httponly=True,
        samesite="lax",
        secure=settings.COOKIE_SECURE,
        max_age=max(0, max_age_seconds),
        path="/api/v1/auth",
    )

    return RegisterResponse(
        access_token=register_response["access_token"],
        token_type=register_response["token_type"]
    )