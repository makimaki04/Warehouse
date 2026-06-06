from __future__ import annotations

import logging

from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.exceptions import ConflictError
from app.domain.commands import StockOperationCommand
from app.domain.constants import INVENTORY_EVENTS_STREAM
from app.domain.events import StockEvent
from app.integrations.events import EventProducer
from app.repositories.stock_agg import StockAggRepository
from app.repositories.stock_events import StockEventsRepository
from app.schemas.events import InventoryEventMessage


logger = logging.getLogger(__name__)


class StockEventsService:
    def __init__(
        self,
        conn: AsyncConnection,
        producer: EventProducer,
    ) -> None:
        self.events = StockEventsRepository(conn)
        self.agg = StockAggRepository(conn)
        self.producer = producer

    async def create_receipt(self, command: StockOperationCommand) -> StockEvent:
        stock_event = self._event_from_command(command)

        await self.agg.ensure_row(stock_event.warehouse, stock_event.sku)

        return await self._create_and_publish_event(stock_event)

    async def create_issue(self, command: StockOperationCommand) -> StockEvent:
        stock_event = self._event_from_command(command)

        current_qty = await self.agg.get_qty(stock_event.warehouse, stock_event.sku)
        if current_qty is None:
            raise ConflictError("Stock item does not exist")

        if current_qty < stock_event.qty:
            logger.warning(
                "Insufficient stock",
                extra={
                    "warehouse": stock_event.warehouse,
                    "sku": stock_event.sku,
                    "requested_qty": stock_event.qty,
                    "current_qty": current_qty,
                },
            )
            raise ConflictError("Insufficient stock")

        return await self._create_and_publish_event(stock_event)

    async def _create_and_publish_event(
        self,
        stock_event: StockEvent,
    ) -> StockEvent:
        event_id = await self.events.create_event(stock_event)

        created_event = StockEvent(
            id=event_id,
            event_type=stock_event.event_type,
            warehouse=stock_event.warehouse,
            sku=stock_event.sku,
            qty=stock_event.qty,
        )

        message = InventoryEventMessage.from_domain(created_event)

        await self.producer.publish(
            INVENTORY_EVENTS_STREAM, message.to_stream_payload()
        )
        logger.info(
            "Stock event created",
            extra={
                "event_id": str(created_event.id),
                "event_type": created_event.event_type,
                "warehouse": created_event.warehouse,
                "sku": created_event.sku,
                "qty": created_event.qty,
            },
        )

        return created_event

    @staticmethod
    def _event_from_command(command: StockOperationCommand) -> StockEvent:
        return StockEvent(
            event_type=command.event_type,
            warehouse=command.warehouse,
            sku=command.sku,
            qty=command.qty,
        )
