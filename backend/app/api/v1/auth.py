from fastapi import APIRouter, Response, Request, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from app.services import auth_service
from app.schemas.auth import RegisterRequest, AuthResponse, LoginRequest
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
        samesite=settings.COOKIE_SAMESITE,
        secure=settings.COOKIE_SECURE,
        max_age=max(0, max_age_seconds),
        path="/api/v1/auth",
    )


@router.post("/auth/login", response_model=AuthResponse)
async def login(payload: LoginRequest, response: Response, db_session: AsyncSession = Depends(get_db_session)):
    auth_data = await auth_service.login(payload=payload, db_session=db_session)

    _set_refresh_token_cookie(
        response=response,
        raw_refresh_token=auth_data["raw_refresh_token"],
        expires_at=auth_data["expires_at"],
    )

    return AuthResponse(
        access_token=auth_data["access_token"],
        token_type=auth_data["token_type"],
        user=auth_data["user"]
    )


@router.post("/auth/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, response: Response, db_session: AsyncSession = Depends(get_db_session)):
    auth_data = await auth_service.register(payload=payload, db_session=db_session)

    _set_refresh_token_cookie(
        response=response,
        raw_refresh_token=auth_data["raw_refresh_token"],
        expires_at=auth_data["expires_at"],
    )

    return AuthResponse(
        access_token=auth_data["access_token"],
        token_type=auth_data["token_type"],
        user=auth_data["user"]
    )


@router.post("/auth/refresh", response_model=AuthResponse)
async def refresh(request: Request, response: Response, db_session: AsyncSession = Depends(get_db_session)):
    raw_refresh_token = request.cookies.get("refresh_token")
    if not raw_refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        auth_data = await auth_service.refresh(raw_refresh_token=raw_refresh_token, db_session=db_session)
    except HTTPException as exc:
        if exc.status_code == status.HTTP_401_UNAUTHORIZED:
            response.delete_cookie(
                key="refresh_token", 
                path="/api/v1/auth",
                httponly=True,
                samesite=settings.COOKIE_SAMESITE,
                secure=settings.COOKIE_SECURE
            )
            set_cookie = response.headers.get("set-cookie")
            if set_cookie:
                headers = dict(exc.headers) if exc.headers else {}
                headers["Set-Cookie"] = set_cookie
                exc.headers = headers
        raise

    _set_refresh_token_cookie(
        response=response,
        raw_refresh_token=auth_data["raw_refresh_token"],
        expires_at=auth_data["expires_at"],
    )

    return AuthResponse(
        access_token=auth_data["access_token"],
        token_type=auth_data["token_type"],
        user=auth_data["user"]
    )


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(request: Request, response: Response, db_session: AsyncSession = Depends(get_db_session)) -> Response:
    refresh_token = request.cookies.get("refresh_token")
    if refresh_token:
        await auth_service.logout(raw_refresh_token=refresh_token, db_session=db_session)

    response.delete_cookie(
        key="refresh_token",
        path="/api/v1/auth",
        httponly=True,
        samesite=settings.COOKIE_SAMESITE,
        secure=settings.COOKIE_SECURE,
    )
    response.status_code = status.HTTP_204_NO_CONTENT
    return response