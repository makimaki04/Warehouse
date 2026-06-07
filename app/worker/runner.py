import logging

from app.domain.constants import (
    CONSUMER_GROUP_NAME,
    CONSUMER_NAME,
    INVENTORY_EVENTS_STREAM,
)
from app.integrations.events import EventConsumer, StreamMessages
from app.worker.handlers import EventHandler

logger = logging.getLogger(__name__)


class EventRunner:
    def __init__(self, consumer: EventConsumer, handler: EventHandler) -> None:
        self._consumer = consumer
        self._handler = handler

    async def run(self) -> None:
        await self._consumer.ensure_group(
            stream_key=INVENTORY_EVENTS_STREAM,
            group=CONSUMER_GROUP_NAME,
        )

        start_id = "0-0"

        while True:
            start_id, reclaimed = await self._consumer.reclaim(
                stream_key=INVENTORY_EVENTS_STREAM,
                group=CONSUMER_GROUP_NAME,
                consumer=CONSUMER_NAME,
                min_idle_time_ms=60_000,
                start_id=start_id,
                count=10,
            )
            await self._process_messages(reclaimed)

            messages = await self._consumer.read(
                stream_key=INVENTORY_EVENTS_STREAM,
                group=CONSUMER_GROUP_NAME,
                consumer=CONSUMER_NAME,
                count=1,
                block_ms=5000,
            )
            await self._process_messages(messages)

    async def stop(self) -> None:
        await self._consumer.close()

    async def _process_messages(self, messages: StreamMessages) -> None:
        for message_id, message in messages:
            try:
                await self._handler.handle(message)
            except Exception:
                logger.exception("Failed to process inventory event")
                continue

            await self._consumer.ack(
                stream_key=INVENTORY_EVENTS_STREAM,
                group=CONSUMER_GROUP_NAME,
                event_id=message_id,
            )
