"""Sesja bazy danych i factory."""
from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import get_settings
from app.database.base import Base


def _get_engine_url() -> str:
    url = get_settings().DATABASE_URL
    if url.startswith("sqlite"):
        url = url.replace("sqlite://", "sqlite+aiosqlite://", 1)
    return url


engine = create_async_engine(
    _get_engine_url(),
    echo=False,
    connect_args={"check_same_thread": False} if "sqlite" in _get_engine_url() else {},
    poolclass=StaticPool if "sqlite" in _get_engine_url() else None,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Generator sesji do dependency injection (FastAPI)."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """Tworzy tabele w bazie (dla SQLite / dev)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
