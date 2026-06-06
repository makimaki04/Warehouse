from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncConnection, create_async_engine

from app.core.config import get_settings


settings = get_settings()
engine = create_async_engine(settings.database_dsn, echo=settings.sql_echo)


async def get_db_connection() -> AsyncGenerator[AsyncConnection, None]:
    async with engine.begin() as conn:
        yield conn


async def close_db_connection() -> None:
    await engine.dispose()
