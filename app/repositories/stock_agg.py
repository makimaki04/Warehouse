from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.tables import stock_agg


class StockAggRepository:
    def __init__(self, conn: AsyncConnection) -> None:
        self._conn = conn

    async def ensure_row(self, warehouse: str, sku: str) -> None:
        query = (
            insert(stock_agg)
            .values(
                warehouse=warehouse,
                sku=sku,
                qty=0,
            )
            .on_conflict_do_nothing(
                index_elements=[stock_agg.c.warehouse, stock_agg.c.sku],
            )
        )

        await self._conn.execute(query)

    async def get_qty(self, warehouse: str, sku: str) -> int | None:
        query = select(stock_agg.c.qty).where(
            stock_agg.c.warehouse == warehouse,
            stock_agg.c.sku == sku,
        )

        result = await self._conn.execute(query)
        return result.scalar_one_or_none()
