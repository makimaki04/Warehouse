from __future__ import annotations

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.connection import get_db_connection
from app.integrations.events import EventProducer
from app.services.stock import StockService
from app.services.stock_event import StockEventsService


def get_event_producer(request: Request) -> EventProducer:
    return request.app.state.event_producer


def get_stock_event_service(
    producer: EventProducer = Depends(get_event_producer),
    conn: AsyncConnection = Depends(get_db_connection),
) -> StockEventsService:
    return StockEventsService(conn, producer)


def get_stock_service(
    conn: AsyncConnection = Depends(get_db_connection),
) -> StockService:
    return StockService(conn)
