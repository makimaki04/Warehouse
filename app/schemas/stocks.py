from pydantic import BaseModel


class StockSkuItemResponse(BaseModel):
    sku: str
    qty: int


class StockResponse(BaseModel):
    warehouse: str
    items: list[StockSkuItemResponse]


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
