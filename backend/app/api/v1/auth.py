from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.services import auth_service
from app.schemas.auth import RegisterRequest, RegisterResponse, LoginRequest, LoginResponse
from app.db.session import get_db_session

router = APIRouter()

@router.post("/auth/login", response_model=LoginResponse)
async def login(payload: LoginRequest, db_session: AsyncSession = Depends(get_db_session)):
    return await auth_service.login(payload=payload, db_session=db_session)


@router.post("/auth/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db_session: AsyncSession = Depends(get_db_session)):
    return await auth_service.register(payload=payload, db_session=db_session)