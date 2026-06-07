from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.domain.enums import EventType
from app.domain.events import StockEvent
from app.schemas.events import InventoryEventMessage


def test_inventory_event_message_converts_domain_event_to_stream_payload() -> None:
    event_id = uuid4()
    event = StockEvent(
        id=event_id,
        event_type=EventType.RECEIPT,
        warehouse="WH-1",
        sku="A-100",
        qty=50,
    )

    message = InventoryEventMessage.from_domain(event)

    assert message.to_stream_payload() == {
        "event_id": str(event_id),
        "event_type": "receipt",
        "warehouse": "WH-1",
        "sku": "A-100",
        "qty": "50",
    }


def test_inventory_event_message_requires_persisted_event_id() -> None:
    event = StockEvent(
        event_type=EventType.RECEIPT,
        warehouse="WH-1",
        sku="A-100",
        qty=50,
    )

    with pytest.raises(ValueError, match="id"):
        InventoryEventMessage.from_domain(event)


def test_inventory_event_message_validates_stream_payload() -> None:
    event_id = uuid4()

    message = InventoryEventMessage.model_validate(
        {
            "event_id": str(event_id),
            "event_type": "issue",
            "warehouse": "WH-1",
            "sku": "A-100",
            "qty": "20",
        }
    )

    assert message.event_id == event_id
    assert message.event_type == EventType.ISSUE
    assert message.qty == 20


def test_inventory_event_message_rejects_non_positive_qty() -> None:
    with pytest.raises(ValidationError):
        InventoryEventMessage.model_validate(
            {
                "event_id": str(uuid4()),
                "event_type": "receipt",
                "warehouse": "WH-1",
                "sku": "A-100",
                "qty": "0",
            }
        )
