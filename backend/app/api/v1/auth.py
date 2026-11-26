from fastapi import APIRouter, Response, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from app.services import auth_service
from app.schemas.auth import RegisterRequest, RegisterResponse, LoginRequest, LoginResponse
from app.db.session import get_db_session
from app.core.config import settings

router = APIRouter()

def _set_refresh_token_cookie(response: Response, raw_refresh_token: str, expires_at: datetime) -> None:
    aware_expiry = (
        expires_at if expires_at.tzinfo is not None else expires_at.replace(tzinfo=timezone.utc)
    )
    max_age_seconds = int((aware_expiry - datetime.now(timezone.utc)).total_seconds())

    response.set_cookie(
        key="refresh_token",
        value=raw_refresh_token,
        httponly=True,
        samesite="none",
        secure=settings.COOKIE_SECURE,
        max_age=max(0, max_age_seconds),
        path="/api/v1/auth",
    )


@router.post("/auth/login", response_model=LoginResponse)
async def login(payload: LoginRequest, response: Response, db_session: AsyncSession = Depends(get_db_session)):
    login_reponse = await auth_service.login(payload=payload, db_session=db_session)

    _set_refresh_token_cookie(
        response=response,
        raw_refresh_token=login_reponse["raw_refresh_token"],
        expires_at=login_reponse["expires_at"],
    )

    return LoginResponse(
        access_token=login_reponse["access_token"],
        token_type=login_reponse["token_type"]
    )


@router.post("/auth/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, response: Response, db_session: AsyncSession = Depends(get_db_session)):
    register_response = await auth_service.register(payload=payload, db_session=db_session)

    _set_refresh_token_cookie(
        response=response,
        raw_refresh_token=register_response["raw_refresh_token"],
        expires_at=register_response["expires_at"],
    )

    return RegisterResponse(
        access_token=register_response["access_token"],
        token_type=register_response["token_type"]
    )