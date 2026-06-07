import asyncio
import logging

from app.core.config import get_settings
from app.core.logging import setup_logging
from app.db.connection import close_db_connection
from app.integrations.events import RedisStreamConsumer
from app.worker.handlers import EventHandler
from app.worker.runner import EventRunner

logger = logging.getLogger(__name__)


async def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)

    redis_consumer = RedisStreamConsumer(settings.redis_dsn)
    handler = EventHandler()
    runner = EventRunner(redis_consumer, handler)

    try:
        logger.info("Starting analytics worker")
        await runner.run()
    finally:
        try:
            await runner.stop()
        finally:
            await close_db_connection()


if __name__ == "__main__":
    asyncio.run(main())
