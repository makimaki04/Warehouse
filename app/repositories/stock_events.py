from __future__ import annotations

from uuid import UUID

from sqlalchemy import insert
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.tables import stock_events
from app.domain.events import StockEvent


class StockEventsRepository:
    def __init__(self, conn: AsyncConnection) -> None:
        self._conn = conn

    async def create_event(self, stock_event: StockEvent) -> UUID:
        query = (
            insert(stock_events)
            .values(
                event_type=stock_event.event_type,
                warehouse=stock_event.warehouse,
                sku=stock_event.sku,
                qty=stock_event.qty,
            )
            .returning(stock_events.c.id)
        )

        result = await self._conn.execute(query)
        return result.scalar_one()
