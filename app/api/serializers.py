from app.domain.events import StockEvent
from app.domain.types import StockItemRow, StockSummaryData
from app.schemas.operations import StockOperationResponse
from app.schemas.stocks import (
    StockResponse,
    StockSkuItemResponse,
    StockSummaryResponse,
    TopSkuItem,
    WarehouseSummaryItem,
)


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


def serialize_stocks(warehouse: str, stocks: list[StockItemRow]) -> StockResponse:
    return StockResponse(
        warehouse=warehouse,
        items=[StockSkuItemResponse(sku=sku, qty=qty) for sku, qty in stocks],
    )


def serialize_stocks_summary(stocks_summary: StockSummaryData) -> StockSummaryResponse:
    return StockSummaryResponse(
        warehouses=[
            WarehouseSummaryItem(
                warehouse=item[0],
                total_qty=item[1],
                sku_count=item[2],
            )
            for item in stocks_summary[0]
        ],
        top_skus=[
            TopSkuItem(
                sku=item[0],
                total_qty=item[1],
            )
            for item in stocks_summary[1]
        ],
    )
