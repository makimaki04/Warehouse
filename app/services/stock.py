from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncConnection

from app.domain.types import StockItemRow, StockSummaryData
from app.repositories.stock_agg import StockAggRepository


class StockService:
    def __init__(self, conn: AsyncConnection) -> None:
        self.agg = StockAggRepository(conn)

    async def get_stock_items(
        self, warehouse: str, sku: str | None = None
    ) -> list[StockItemRow]:
        return await self.agg.get_stock_items(warehouse, sku)

    async def get_stock_summary(self, top_n: int = 5) -> StockSummaryData:
        warehouses = await self.agg.get_warehouses_summary()
        top_skus = await self.agg.get_top_skus(top_n)

        return warehouses, top_skus
