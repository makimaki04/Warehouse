from app.domain.events import StockEvent
from app.schemas.operations import StockOperationResponse


def serialize_stock_event(stock_event: StockEvent) -> StockOperationResponse:
    if stock_event.id is None:
        raise ValueError("Stock event id is required")

    return StockOperationResponse(
        event_id=stock_event.id,
        event_type=stock_event.event_type,
        warehouse=stock_event.warehouse,
        sku=stock_event.sku,
        qty=stock_event.qty,
    )