from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import get_stock_event_service
from app.api.serializers import serialize_stock_event
from app.domain.commands import StockOperationCommand
from app.domain.enums import EventType
from app.schemas.operations import StockOperationRequest, StockOperationResponse
from app.services.stock_event import StockEventsService


router = APIRouter(prefix="/issues", tags=["operations"])


@router.post(
    "",
    response_model=StockOperationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_issue(
    payload: StockOperationRequest,
    service: Annotated[StockEventsService, Depends(get_stock_event_service)],
) -> StockOperationResponse:
    command = StockOperationCommand(
        event_type=EventType.ISSUE,
        warehouse=payload.warehouse,
        sku=payload.sku,
        qty=payload.qty,
    )

    stock_event = await service.create_issue(command)
    return serialize_stock_event(stock_event)
