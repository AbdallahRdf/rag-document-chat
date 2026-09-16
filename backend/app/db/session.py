from typing import AsyncGenerator
import psycopg
from app.core.config import settings

async def get_db_connection() -> AsyncGenerator[psycopg.AsyncConnection, None]:
    async with await psycopg.AsyncConnection.connect(settings.DATABASE_URL) as connection:
        yield connection
    