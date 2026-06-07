from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.enums import EventType
from app.domain.events import StockEvent


class InventoryEventMessage(BaseModel):
    event_id: UUID
    event_type: EventType
    warehouse: str
    sku: str
    qty: int = Field(gt=0)

    @classmethod
    def from_domain(cls, event: StockEvent) -> "InventoryEventMessage":
        if event.id is None:
            raise ValueError("Stock event must have id before publishing")

        return cls(
            event_id=event.id,
            event_type=event.event_type,
            warehouse=event.warehouse,
            sku=event.sku,
            qty=event.qty,
        )

    def to_domain(self) -> StockEvent:
        return StockEvent(
            id=self.event_id,
            event_type=self.event_type,
            warehouse=self.warehouse,
            sku=self.sku,
            qty=self.qty,
        )

    @classmethod
    def from_stream_payload(cls, payload: dict[str, str]) -> "InventoryEventMessage":
        return cls.model_validate(payload)

    def to_stream_payload(self) -> dict[str, str]:
        return {
            "event_id": str(self.event_id),
            "event_type": self.event_type.value,
            "warehouse": self.warehouse,
            "sku": self.sku,
            "qty": str(self.qty),
        }
