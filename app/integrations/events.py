from __future__ import annotations

import logging
from typing import Mapping, Protocol

from redis.asyncio import from_url
from redis.exceptions import ResponseError


logger = logging.getLogger(__name__)


class EventProducer(Protocol):
    async def publish(self, stream_key: str, payload: Mapping[str, str]) -> str: ...

    async def close(self) -> None: ...


class RedisStreamProducer(EventProducer):
    def __init__(self, redis_dsn: str) -> None:
        self._redis = from_url(redis_dsn, decode_responses=True)

    async def publish(self, stream_key: str, payload: Mapping[str, str]) -> str:
        message_id = await self._redis.xadd(stream_key, dict(payload))
        logger.debug(
            "Redis stream message published",
            extra={"stream_key": stream_key, "message_id": message_id},
        )
        return message_id

    async def close(self) -> None:
        await self._redis.aclose()


StreamMessage = tuple[str, dict[str, str]]
StreamMessages = list[StreamMessage]


class EventConsumer(Protocol):
    async def ensure_group(self, stream_key: str, group: str) -> None: ...

    async def reclaim(
        self,
        *,
        stream_key: str,
        group: str,
        consumer: str,
        min_idle_time_ms: int,
        start_id: str = "0-0",
        count: int = 10,
    ) -> tuple[str, StreamMessages]: ...

    async def read(
        self,
        *,
        group: str,
        consumer: str,
        stream_key: str,
        count: int,
        block_ms: int,
    ) -> StreamMessages: ...

    async def ack(self, *, stream_key: str, group: str, event_id: str) -> None: ...

    async def close(self) -> None: ...


class RedisStreamConsumer(EventConsumer):
    def __init__(self, redis_dsn: str) -> None:
        self._redis = from_url(redis_dsn, decode_responses=True)

    async def ensure_group(self, stream_key: str, group: str) -> None:
        try:
            await self._redis.xgroup_create(
                name=stream_key,
                groupname=group,
                id="$",
                mkstream=True,
            )

            logger.info(
                "Redis stream group created",
                extra={"stream_key": stream_key, "group": group},
            )
        except ResponseError as exc:
            if "BUSYGROUP" in str(exc):
                logger.debug(
                    "Redis stream group already exists",
                    extra={"stream_key": stream_key, "group": group},
                )
                return

            logger.exception(
                "Failed to create Redis stream group",
                extra={"stream_key": stream_key, "group": group},
            )
            raise

    async def reclaim(
        self,
        *,
        stream_key: str,
        group: str,
        consumer: str,
        min_idle_time_ms: int,
        start_id: str = "0-0",
        count: int = 10,
    ) -> tuple[str, StreamMessages]:
        result = await self._redis.xautoclaim(
            name=stream_key,
            groupname=group,
            consumername=consumer,
            min_idle_time=min_idle_time_ms,
            start_id=start_id,
            count=count,
        )

        next_start_id, raw_messages, _deleted = result

        messages: StreamMessages = [
            (message_id, fields) for message_id, fields in raw_messages
        ]

        return next_start_id, messages

    async def read(
        self,
        *,
        group: str,
        consumer: str,
        stream_key: str,
        count: int,
        block_ms: int,
    ) -> StreamMessages:
        result = await self._redis.xreadgroup(
            groupname=group,
            consumername=consumer,
            streams={stream_key: ">"},
            count=count,
            block=block_ms,
        )

        messages: StreamMessages = []

        for _, stream_messages in result:
            for event_id, fields in stream_messages:
                messages.append((event_id, fields))

        return messages

    async def ack(self, *, stream_key: str, group: str, event_id: str) -> None:
        await self._redis.xack(stream_key, group, event_id)
        logger.debug(
            "Redis stream message acknowledged",
            extra={"stream_key": stream_key, "group": group, "event_id": event_id},
        )

    async def close(self) -> None:
        await self._redis.aclose()
