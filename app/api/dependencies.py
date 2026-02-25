"""Zależności FastAPI - sesja DB."""
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Generator sesji DB dla API."""
    async for session in get_db():
        yield session


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Generator sesji DB dla API."""
    async for session in get_db():
        yield session