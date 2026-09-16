from contextlib import asynccontextmanager
from fastapi import FastAPI
from psycopg_pool import AsyncConnectionPool
from app.core.ml import embedding_service
from app.core.config import settings
from app.api.v1.ingest import router as ingest_router
from app.api.v1.chat import router as chat_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize connection pooling
    app.state.pool = AsyncConnectionPool(
        conninfo=settings.DATABASE_URL,
        min_size=2,
        max_size=10,
        open=False
    )   
    
    await app.state.pool.open()
    await app.state.pool.wait()

    # Check the database is set up
    async with app.state.pool.connection() as connection:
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
            await cursor.execute("""
                CREATE INDEX IF NOT EXISTS documents_embedding_hnsw_idx
                ON documents USING hnsw(embedding vector_l2_ops)
            """)
        await connection.commit()

    # Load Embedding model into memory
    embedding_service.load_model()

    yield
    await app.state.pool.close()
    print("Shutting down RAG engine...")


app = FastAPI(title="Enterprise RAG Engine", lifespan=lifespan)

@app.get('/health')
def health_check():
    return {"status":"ok"}

app.include_router(router=ingest_router, prefix="/api/v1", tags=["Ingest"])
app.include_router(router=chat_router, prefix="/api/v1", tags=["Chat"])