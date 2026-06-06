from pydantic import BaseModel


class StockItemResponse(BaseModel):
    warehouse: str
    sku: str
    qty: int


class WarehouseSummaryItem(BaseModel):
    warehouse: str
    total_qty: int
    sku_count: int


class TopSkuItem(BaseModel):
    sku: str
    total_qty: int


class StockSummaryResponse(BaseModel):
    warehouses: list[WarehouseSummaryItem]
    top_skus: list[TopSkuItem]
