from fastapi import Request
from collections.abc import AsyncIterator

async def get_db_connection(request: Request) -> AsyncIterator:
    async with request.app.state.pool.connection() as connection:
        yield connection
    