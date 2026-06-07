from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncConnection, create_async_engine

from app.core.config import get_settings

settings = get_settings()
engine = create_async_engine(settings.database_dsn, echo=settings.sql_echo)


@asynccontextmanager
async def db_connection() -> AsyncIterator[AsyncConnection]:
    async with engine.begin() as conn:
        yield conn


async def get_db_connection() -> AsyncGenerator[AsyncConnection, None]:
    async with engine.connect() as conn:
        yield conn


async def close_db_connection() -> None:
    await engine.dispose()
