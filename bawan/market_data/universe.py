"""Universe seam for the screening domain (P3c R4).

Verbatim extraction of the market-data universe primitives -- the ``md_stocks``
metadata/table and ``list_symbols`` -- from the legacy persistent price-bar
storage module. Only these three symbols are ported; no other logic from the
reference module belongs to the screening domain.
"""
# P3c seam extraction, R4: verbatim from maverick-mcp/maverick/market_data/data.py
# (METADATA :32, MD_STOCKS Table :34-42, list_symbols :108-119 only; no spec node
# cites it). SQLAlchemy imports pruned to actual usage; all other lines identical.

from sqlalchemy import Column, DateTime, Integer, MetaData, String, Table, select
from sqlalchemy.orm import Session

METADATA = MetaData()

MD_STOCKS = Table(
    "md_stocks",
    METADATA,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("symbol", String(20), nullable=False, unique=True, index=True),
    Column("company_name", String(255), nullable=True),
    Column("history_refreshed_at", DateTime(timezone=True), nullable=True),
    Column("history_generation", Integer, nullable=True),
)


def list_symbols(session: Session) -> list[str]:
    """Return every symbol registered in ``md_stocks``, alphabetically.

    The public entry point other domains (e.g. screening's default universe)
    use to enumerate known symbols without reaching into ``MD_STOCKS`` directly.
    """
    return list(
        session.execute(
            select(MD_STOCKS.c.symbol).distinct().order_by(MD_STOCKS.c.symbol)
        ).scalars()
    )
