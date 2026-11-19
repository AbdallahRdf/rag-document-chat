import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from app.core.ml import embedding_service
from app.core.config import settings
from app.api.v1 import ingest, chats_crud, chat_ai, files, auth

from sqlalchemy import select
from app.models.user import User
import app.models.refreshToken
import app.models.chat
import app.models.file
import app.models.chunk
import app.models.message

MOCK_USER_ID = uuid.UUID("8b47c0d9-a5a3-4ac6-9320-abf989acd7f0")

@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = create_async_engine(
        settings.DATABASE_URL,
        pool_size=10,
        max_overflow=0,
        pool_pre_ping=True,
    )
    
    app.state.engine = engine
    app.state.session_factory = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    async with app.state.session_factory() as session:
        async with session.begin():
            result = await session.execute(select(User).where(User.id == MOCK_USER_ID))
            user = result.scalar_one_or_none()
            if not user:
                mock_user = User(
                    id=MOCK_USER_ID,
                    first_name="Test",
                    last_name="User",
                    email="test@stratum.rag",
                    hashed_password="not-a-real-password"
                )
                session.add(mock_user)
                await session.commit()

    embedding_service.load_model()

    try:
        yield
    finally:
        await engine.dispose()
        

app = FastAPI(title="Enterprise RAG Engine", lifespan=lifespan)

@app.get('/health')
def health_check():
    return {"status":"ok"}

app.include_router(router=auth.router, prefix="/api/v1", tags=["Auth"])
app.include_router(router=ingest.router, prefix="/api/v1", tags=["Ingest"])
app.include_router(router=chats_crud.router, prefix="/api/v1", tags=["Chats CRUD"])
app.include_router(router=chat_ai.router, prefix="/api/v1", tags=["Chat AI Pipeline"])
app.include_router(router=files.router, prefix="/api/v1", tags=["Files"])