from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.api.serializers import serialize_stock_event
from app.domain.enums import EventType
from app.domain.events import StockEvent
from app.schemas.operations import StockOperationRequest


def test_stock_operation_request_validates_positive_qty() -> None:
    with pytest.raises(ValidationError):
        StockOperationRequest.model_validate(
            {
                "warehouse": "WH-1",
                "sku": "A-100",
                "qty": 0,
            }
        )


def test_serialize_stock_event_maps_domain_event_to_response() -> None:
    event_id = uuid4()
    event = StockEvent(
        id=event_id,
        event_type=EventType.RECEIPT,
        warehouse="WH-1",
        sku="A-100",
        qty=50,
    )

    response = serialize_stock_event(event)

    assert response.event_id == event_id
    assert response.event_type == EventType.RECEIPT
    assert response.warehouse == "WH-1"
    assert response.sku == "A-100"
    assert response.qty == 50


def test_serialize_stock_event_requires_event_id() -> None:
    event = StockEvent(
        event_type=EventType.RECEIPT,
        warehouse="WH-1",
        sku="A-100",
        qty=50,
    )

    with pytest.raises(ValueError, match="id"):
        serialize_stock_event(event)
