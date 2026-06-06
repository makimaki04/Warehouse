from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.enums import EventType


class StockOperationRequest(BaseModel):
    sku: str = Field(min_length=1, max_length=30)
    warehouse: str = Field(min_length=1, max_length=30)
    qty: int = Field(gt=0)


class StockOperationResponse(BaseModel):
    event_id: UUID
    event_type: EventType
    sku: str
    warehouse: str
    qty: int
