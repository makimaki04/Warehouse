from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.domain.enums import EventType


@dataclass(frozen=True, slots=True)
class StockEvent:
    event_type: EventType
    warehouse: str
    sku: str
    qty: int
    id: UUID | None = None
