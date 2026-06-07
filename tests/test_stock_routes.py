from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

from app.api.deps import get_stock_service
from app.api.routes.stocks import router
from app.core.exceptions import AppError
from app.domain.types import StockItemRow, StockSummaryData


class FakeStockService:
    def __init__(
        self,
        *,
        stock_items: list[StockItemRow] | None = None,
        summary: StockSummaryData | None = None,
    ) -> None:
        self.stock_items = stock_items or []
        self.summary = summary or ([], [])
        self.stock_calls: list[tuple[str, str | None]] = []
        self.summary_calls: list[int] = []

    async def get_stock_items(
        self,
        warehouse: str,
        sku: str | None = None,
    ) -> list[StockItemRow]:
        self.stock_calls.append((warehouse, sku))
        return self.stock_items

    async def get_stock_summary(self, top_n: int = 5) -> StockSummaryData:
        self.summary_calls.append(top_n)
        return self.summary


def build_client(service: FakeStockService) -> TestClient:
    app = FastAPI()

    @app.exception_handler(AppError)
    async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"message": exc.message},
        )

    app.include_router(router)
    app.dependency_overrides[get_stock_service] = lambda: service

    return TestClient(app)


def test_get_stock_returns_warehouse_items() -> None:
    service = FakeStockService(stock_items=[("A-100", 70), ("B-200", 25)])
    client = build_client(service)

    response = client.get("/stock", params={"warehouse": "WH-1"})

    assert response.status_code == 200
    assert response.json() == {
        "warehouse": "WH-1",
        "items": [
            {"sku": "A-100", "qty": 70},
            {"sku": "B-200", "qty": 25},
        ],
    }
    assert service.stock_calls == [("WH-1", None)]


def test_get_stock_returns_404_for_missing_concrete_sku() -> None:
    service = FakeStockService(stock_items=[])
    client = build_client(service)

    response = client.get(
        "/stock",
        params={"warehouse": "WH-1", "sku": "A-100"},
    )

    assert response.status_code == 404
    assert response.json() == {"message": "Stock item not found"}
    assert service.stock_calls == [("WH-1", "A-100")]


def test_get_stock_summary_returns_aggregates() -> None:
    service = FakeStockService(
        summary=(
            [("WH-1", 95, 2), ("WH-2", 50, 1)],
            [("A-100", 120), ("B-200", 25)],
        )
    )
    client = build_client(service)

    response = client.get("/stock/summary", params={"top_n": 2})

    assert response.status_code == 200
    assert response.json() == {
        "warehouses": [
            {"warehouse": "WH-1", "total_qty": 95, "sku_count": 2},
            {"warehouse": "WH-2", "total_qty": 50, "sku_count": 1},
        ],
        "top_skus": [
            {"sku": "A-100", "total_qty": 120},
            {"sku": "B-200", "total_qty": 25},
        ],
    }
    assert service.summary_calls == [2]
