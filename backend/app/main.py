from contextlib import asynccontextmanager
from fastapi import FastAPI
import psycopg
from app.core.ml import embedding_service
from app.core.config import settings
from app.api.v1.ingest import router as ingest_router
from app.api.v1.chat import router as chat_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with await psycopg.AsyncConnection.connect(settings.DATABASE_URL) as connection:
        async with connection.cursor() as cursor:
            await cursor.execute("CREATE EXTENSION IF NOT EXISTS vector")
            await cursor.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id SERIAL PRIMARY KEY,
                    content TEXT NOT NULL,
                    embedding VECTOR(384),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
        await connection.commit()

    embedding_service.load_model()
    yield
    print("Shutting down RAG engine...")

app = FastAPI(title="Enterprise RAG Engine", lifespan=lifespan)

@app.get('/health')
def health_check():
    return {"status":"ok"}

app.include_router(router=ingest_router, prefix="/api/v1", tags=["Ingest"])
app.include_router(router=chat_router, prefix="/api/v1", tags=["Chat"])