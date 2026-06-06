from __future__ import annotations

from dataclasses import dataclass

from app.domain.enums import EventType


@dataclass(frozen=True, slots=True)
class StockOperationCommand:
    event_type: EventType
    warehouse: str
    sku: str
    qty: int
