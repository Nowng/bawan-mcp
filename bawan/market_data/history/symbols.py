"""Symbols MCP tool (rtk A1 port) — enumerate stocks that have price history.

Ports ``parallel-rtk/src/parallel_rtk/data.py`` ``list_symbols`` (the md_stocks
⋈ md_price_bars aggregate SQL) to bawan conventions:

* Module-global engine seam (``configure`` / ``_require_engine``) matching the
  Phase 1b ``price_history`` tool pattern.
* Errors come back as ``{"status": "error", "error": ...}`` dicts (the
  maverick tool contract), not raised.
* Dates serialize to ``YYYY-MM-DD`` strings (raw ``text()`` rows may carry
  ``date`` objects or driver strings; ``_iso`` normalizes both).
"""

from typing import Any

from bawan.platform.registry import ToolRegistrar

_READ_ONLY_ANNOTATIONS = {"read_only_hint": True}

# Verbatim port of parallel-rtk data.py list_symbols SQL.
_LIST_SYMBOLS_SQL = """
SELECT s.symbol        AS symbol,
       s.company_name  AS company_name,
       MIN(b.date)     AS first_date,
       MAX(b.date)     AS last_date,
       COUNT(b.id)     AS bar_count
FROM md_stocks s
JOIN md_price_bars b ON b.stock_id = s.id
GROUP BY s.id, s.symbol, s.company_name
ORDER BY s.symbol
"""

_engine = None


def configure(engine) -> None:
    """Wire the module-level engine instance every tool function calls through.

    Same globals-based seam the price-history tools use: the server assembly
    (or tests) injects the engine here; tool functions stay free of
    engine-construction concerns.
    """
    global _engine
    _engine = engine


def _require_engine():
    if _engine is None:
        raise RuntimeError(
            "bawan.market_data.history.symbols: configure(engine) was not called"
        )
    return _engine


def _iso(value: Any) -> Any:
    """Normalize a SQL date/driver value to a ``YYYY-MM-DD`` string."""
    if value is None:
        return None
    return value.isoformat() if hasattr(value, "isoformat") else str(value)


async def list_symbols() -> dict[str, Any]:
    """List every symbol with price bars: symbol, company, first/last date, bar count."""
    try:
        engine = _require_engine()

        from sqlalchemy import text
        from sqlalchemy.orm import sessionmaker

        from bawan.platform.db import read_only_session_scope

        session_factory = sessionmaker(engine)
        with read_only_session_scope(session_factory) as session:
            rows = session.execute(text(_LIST_SYMBOLS_SQL)).mappings().all()

        symbols = [
            {
                "symbol": row["symbol"],
                "company_name": row["company_name"],
                "first_date": _iso(row["first_date"]),
                "last_date": _iso(row["last_date"]),
                "bar_count": int(row["bar_count"]),
            }
            for row in rows
        ]
        return {"symbols": symbols, "record_count": len(symbols)}
    except Exception as exc:  # noqa: BLE001 — any failure becomes {"status":"error"}
        return {"status": "error", "error": str(exc)}


def register_tools(registrar: ToolRegistrar) -> None:
    """Register the symbols tool with an explicit name + read-only hint."""
    registrar.tool(name="market_data_list_symbols", annotations=_READ_ONLY_ANNOTATIONS)(
        list_symbols
    )
