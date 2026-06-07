from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_stock_service
from app.api.serializers import serialize_stocks, serialize_stocks_summary
from app.core.exceptions import NotFoundError
from app.schemas.stocks import StockResponse, StockSummaryResponse
from app.services.stock import StockService

router = APIRouter(prefix="/stock", tags=["stock"])


@router.get(
    "",
    response_model=StockResponse,
)
async def get_stock(
    warehouse: Annotated[str, Query(min_length=1, max_length=30)],
    service: Annotated[StockService, Depends(get_stock_service)],
    sku: Annotated[str | None, Query(min_length=1, max_length=30)] = None,
) -> StockResponse:
    result = await service.get_stock_items(warehouse, sku)
    if sku is not None and not result:
        raise NotFoundError("Stock item not found")

    return serialize_stocks(warehouse, result)


@router.get(
    "/summary",
    response_model=StockSummaryResponse,
)
async def get_stock_summary(
    service: Annotated[StockService, Depends(get_stock_service)],
    top_n: Annotated[int, Query(gt=0, le=150)] = 5,
) -> StockSummaryResponse:
    result = await service.get_stock_summary(top_n)
    return serialize_stocks_summary(result)
