from fastapi import Request
from collections.abc import AsyncIterator
from sqlalchemy.ext.asyncio import AsyncSession

async def get_db_session(request: Request) -> AsyncIterator[AsyncSession]:
    async with request.app.state.session_factory() as session:
        yield session
    