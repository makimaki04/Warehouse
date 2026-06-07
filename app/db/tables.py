from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    Enum,
    Integer,
    String,
    Table,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID

from app.db.metadata import metadata
from app.domain.enums import EventType

stock_events = Table(
    "stock_events",
    metadata,
    Column("id", UUID, primary_key=True, server_default=text("gen_random_uuid()")),
    Column(
        "event_type",
        Enum(
            EventType,
            name="stock_event_type",
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    ),
    Column("warehouse", String(30), nullable=False),
    Column("sku", String(30), nullable=False),
    Column("qty", Integer, nullable=False),
    Column(
        "created_at", DateTime(timezone=True), nullable=False, server_default=func.now()
    ),
    CheckConstraint("qty > 0", name="ck_stock_events_qty_positive"),
)

stock_agg = Table(
    "stock_agg",
    metadata,
    Column("warehouse", String(30), primary_key=True),
    Column("sku", String(30), primary_key=True),
    Column("qty", Integer, nullable=False, server_default=text("0")),
    Column(
        "updated_at", DateTime(timezone=True), nullable=False, server_default=func.now()
    ),
    CheckConstraint("qty >= 0", name="ck_stock_agg_qty_non_negative"),
)
