from uuid import UUID, uuid4

import pytest

from app.core.exceptions import ConflictError
from app.domain.commands import StockOperationCommand
from app.domain.constants import INVENTORY_EVENTS_STREAM
from app.domain.enums import EventType
from app.domain.events import StockEvent
from app.services import stock_event as stock_event_module
from app.services.stock_event import StockEventsService


class FakeEventsRepository:
    def __init__(self, event_id: UUID) -> None:
        self.event_id = event_id
        self.created_events: list[StockEvent] = []

    async def create_event(self, stock_event: StockEvent) -> UUID:
        self.created_events.append(stock_event)
        return self.event_id


class FakeAggRepository:
    def __init__(self, qty: int | None = None) -> None:
        self.qty = qty
        self.ensure_calls: list[tuple[str, str]] = []
        self.get_qty_calls: list[tuple[str, str]] = []

    async def ensure_row(self, warehouse: str, sku: str) -> None:
        self.ensure_calls.append((warehouse, sku))

    async def get_qty(self, warehouse: str, sku: str) -> int | None:
        self.get_qty_calls.append((warehouse, sku))
        return self.qty


class FakeProducer:
    def __init__(self) -> None:
        self.published: list[tuple[str, dict[str, str]]] = []

    async def publish(self, stream_key: str, payload: dict[str, str]) -> str:
        self.published.append((stream_key, payload))
        return "1-0"

    async def close(self) -> None:
        return None


def build_service(
    monkeypatch: pytest.MonkeyPatch,
    *,
    events_repo: FakeEventsRepository,
    agg_repo: FakeAggRepository,
    producer: FakeProducer,
) -> StockEventsService:
    monkeypatch.setattr(
        stock_event_module,
        "StockEventsRepository",
        lambda conn: events_repo,
    )
    monkeypatch.setattr(
        stock_event_module,
        "StockAggRepository",
        lambda conn: agg_repo,
    )
    return StockEventsService(conn=object(), producer=producer)  # type: ignore[arg-type]


@pytest.mark.asyncio
async def test_create_receipt_ensures_aggregate_row_creates_event_and_publishes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    event_id = uuid4()
    events_repo = FakeEventsRepository(event_id)
    agg_repo = FakeAggRepository()
    producer = FakeProducer()
    service = build_service(
        monkeypatch,
        events_repo=events_repo,
        agg_repo=agg_repo,
        producer=producer,
    )

    event = await service.create_receipt(
        StockOperationCommand(
            event_type=EventType.RECEIPT,
            warehouse="WH-1",
            sku="A-100",
            qty=50,
        )
    )

    assert event == StockEvent(
        id=event_id,
        event_type=EventType.RECEIPT,
        warehouse="WH-1",
        sku="A-100",
        qty=50,
    )
    assert agg_repo.ensure_calls == [("WH-1", "A-100")]
    assert events_repo.created_events == [
        StockEvent(
            event_type=EventType.RECEIPT,
            warehouse="WH-1",
            sku="A-100",
            qty=50,
        )
    ]
    assert producer.published == [
        (
            INVENTORY_EVENTS_STREAM,
            {
                "event_id": str(event_id),
                "event_type": "receipt",
                "warehouse": "WH-1",
                "sku": "A-100",
                "qty": "50",
            },
        )
    ]


@pytest.mark.asyncio
async def test_create_issue_rejects_missing_stock(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    events_repo = FakeEventsRepository(uuid4())
    agg_repo = FakeAggRepository(qty=None)
    producer = FakeProducer()
    service = build_service(
        monkeypatch,
        events_repo=events_repo,
        agg_repo=agg_repo,
        producer=producer,
    )

    with pytest.raises(ConflictError, match="does not exist"):
        await service.create_issue(
            StockOperationCommand(
                event_type=EventType.ISSUE,
                warehouse="WH-1",
                sku="A-100",
                qty=20,
            )
        )

    assert events_repo.created_events == []
    assert producer.published == []


@pytest.mark.asyncio
async def test_create_issue_rejects_insufficient_stock(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    events_repo = FakeEventsRepository(uuid4())
    agg_repo = FakeAggRepository(qty=10)
    producer = FakeProducer()
    service = build_service(
        monkeypatch,
        events_repo=events_repo,
        agg_repo=agg_repo,
        producer=producer,
    )

    with pytest.raises(ConflictError, match="Insufficient stock"):
        await service.create_issue(
            StockOperationCommand(
                event_type=EventType.ISSUE,
                warehouse="WH-1",
                sku="A-100",
                qty=20,
            )
        )

    assert events_repo.created_events == []
    assert producer.published == []


@pytest.mark.asyncio
async def test_create_issue_creates_event_and_publishes_when_stock_is_enough(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    event_id = uuid4()
    events_repo = FakeEventsRepository(event_id)
    agg_repo = FakeAggRepository(qty=25)
    producer = FakeProducer()
    service = build_service(
        monkeypatch,
        events_repo=events_repo,
        agg_repo=agg_repo,
        producer=producer,
    )

    event = await service.create_issue(
        StockOperationCommand(
            event_type=EventType.ISSUE,
            warehouse="WH-1",
            sku="A-100",
            qty=20,
        )
    )

    assert event.id == event_id
    assert event.event_type == EventType.ISSUE
    assert agg_repo.ensure_calls == []
    assert agg_repo.get_qty_calls == [("WH-1", "A-100")]
    assert producer.published[0][0] == INVENTORY_EVENTS_STREAM
    assert producer.published[0][1]["event_type"] == "issue"
