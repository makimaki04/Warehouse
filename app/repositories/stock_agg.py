from __future__ import annotations

from sqlalchemy import desc, distinct, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.exceptions import NotFoundError
from app.db.tables import stock_agg
from app.domain.types import StockItemRow, TopSkuRow, WarehouseSummaryRow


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

    async def get_qty_by_sku(self, warehouse: str, sku: str) -> int | None:
        query = select(stock_agg.c.qty).where(
            stock_agg.c.warehouse == warehouse,
            stock_agg.c.sku == sku,
        )

        result = await self._conn.execute(query)
        return result.scalar_one_or_none()

    async def get_stock_items(
        self, warehouse: str, sku: str | None = None
    ) -> list[StockItemRow]:
        query = select(stock_agg.c.sku, stock_agg.c.qty).where(
            stock_agg.c.warehouse == warehouse
        )

        if sku is not None:
            query = query.where(stock_agg.c.sku == sku)

        query = query.order_by(stock_agg.c.sku)

        result = await self._conn.execute(query)
        return [(row.sku, row.qty) for row in result.all()]

    async def update_delta(self, warehouse: str, sku: str, delta: int) -> None:
        query = (
            update(stock_agg)
            .where(
                stock_agg.c.warehouse == warehouse,
                stock_agg.c.sku == sku,
            )
            .values(
                qty=stock_agg.c.qty + delta,
                updated_at=func.now(),
            )
        )

        result = await self._conn.execute(query)

        if result.rowcount == 0:
            raise NotFoundError("Stock aggregate row does not exist")

    async def get_warehouses_summary(self) -> list[WarehouseSummaryRow]:
        query = (
            select(
                stock_agg.c.warehouse,
                func.sum(stock_agg.c.qty).label("total_qty"),
                func.count(distinct(stock_agg.c.sku)).label("sku_count"),
            )
            .group_by(stock_agg.c.warehouse)
            .order_by(stock_agg.c.warehouse)
        )

        result = await self._conn.execute(query)
        return [(row.warehouse, row.total_qty, row.sku_count) for row in result.all()]

    async def get_top_skus(self, top_n: int = 5) -> list[TopSkuRow]:
        sku_total_subquery = (
            select(
                stock_agg.c.sku.label("sku"),
                func.sum(stock_agg.c.qty).label("total_qty"),
            )
            .group_by(stock_agg.c.sku)
            .subquery("sku_totals")
        )

        query = (
            select(
                sku_total_subquery.c.sku,
                sku_total_subquery.c.total_qty,
            )
            .order_by(desc(sku_total_subquery.c.total_qty))
            .limit(top_n)
        )

        result = await self._conn.execute(query)
        return [(row.sku, row.total_qty) for row in result.all()]
