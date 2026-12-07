from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from app.core.ml import embedding_service
from app.core.config import settings
from app.api.v1 import ingest, chats_crud, chat_ai, files, auth

import app.models.user
import app.models.refreshToken
import app.models.chat
import app.models.file
import app.models.chunk
import app.models.message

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

    embedding_service.load_model()

    try:
        yield
    finally:
        await engine.dispose()
        

app = FastAPI(title="Enterprise RAG Engine", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)

@app.get('/health')
def health_check():
    return {"status":"ok"}

app.include_router(router=auth.router, prefix="/api/v1", tags=["Auth"])
app.include_router(router=ingest.router, prefix="/api/v1", tags=["Ingest"])
app.include_router(router=chats_crud.router, prefix="/api/v1", tags=["Chats CRUD"])
app.include_router(router=chat_ai.router, prefix="/api/v1", tags=["Chat AI Pipeline"])
app.include_router(router=files.router, prefix="/api/v1", tags=["Files"])