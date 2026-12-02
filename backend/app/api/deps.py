from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import jwt
import uuid
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import get_db_session
from app.models.user import User

# Tells FastAPI where the client sends credentials to get a token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

async def get_current_user(
    token: str = Depends(oauth2_scheme), 
    db: AsyncSession = Depends(get_db_session)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        sub: str = payload.get("sub")
        if not isinstance(sub, str):
            raise credentials_exception
        parsed_user_id = uuid.UUID(sub)
    except (jwt.PyJWTError, ValueError):
        # Catches expired tokens, invalid signatures, malformed strings
        raise credentials_exception

    user = await db.get(User, parsed_user_id)
    if user is None:
        raise credentials_exception

    return user