from __future__ import annotations

from app.db.connection import db_connection
from app.domain.enums import EventType
from app.repositories.stock_agg import StockAggRepository
from app.schemas.events import InventoryEventMessage


class EventHandler:
    async def handle(self, payload: dict[str, str]) -> None:
        message = InventoryEventMessage.from_stream_payload(payload)
        event = message.to_domain()

        delta = event.qty if event.event_type == EventType.RECEIPT else -event.qty

        async with db_connection() as conn:
            repo = StockAggRepository(conn)
            await repo.update_delta(event.warehouse, event.sku, delta)
