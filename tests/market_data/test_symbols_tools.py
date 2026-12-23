"""Tool-layer tests for the rtk A1 port: ``market_data_list_symbols``.

Offline only: tmp SQLite built from ``METADATA`` (md_stocks + md_price_bars),
no live API. Covers the maverick/rtk ``data.py`` list_symbols SQL contract —
symbol ordering, bar counts, ``YYYY-MM-DD`` date strings, record_count, the
error-dict contract on a broken engine, and the empty-universe path.
"""

from datetime import date

import pytest

from bawan.market_data.history import symbols as tools
from bawan.market_data.history.symbols import list_symbols, register_tools
from bawan.market_data.price_history_store import MD_PRICE_BARS
from bawan.market_data.universe import MD_STOCKS, METADATA
from bawan.platform.config import DatabaseSettings
from bawan.platform.db import create_engine_from_settings


@pytest.fixture
def tmp_engine(tmp_path):
    engine = create_engine_from_settings(DatabaseSettings(url=f"sqlite:///{tmp_path}/symbols.db"))
    yield engine
    engine.dispose()


@pytest.fixture(autouse=True)
def reset_symbols_engine():
    """Reset the module-global engine seam between tests (P1b conftest precedent)."""
    previous = tools._engine
    tools._engine = None
    yield
    tools._engine = previous


class _FakeRegistrar:
    """Minimal ToolRegistrar stand-in: records name + annotations per tool."""

    def __init__(self):
        self.tools: dict[str, tuple] = {}

    def tool(self, name=None, annotations=None):
        def deco(fn):
            self.tools[name or fn.__name__] = (fn, annotations)
            return fn

        return deco


def _insert_stock(engine, symbol: str, company_name, dates: list[date]) -> None:
    with engine.begin() as conn:
        stock_id = conn.execute(
            MD_STOCKS.insert().values(symbol=symbol, company_name=company_name)
        ).inserted_primary_key[0]
        conn.execute(
            MD_PRICE_BARS.insert(),
            [
                {
                    "stock_id": stock_id,
                    "date": d,
                    "open": 1.0,
                    "high": 1.0,
                    "low": 1.0,
                    "close": 1.0,
                    "volume": 100,
                }
                for d in dates
            ],
        )


async def test_list_symbols_sorted_with_counts_and_iso_dates(tmp_engine):
    METADATA.create_all(tmp_engine)
    _insert_stock(tmp_engine, "2330", "台積電", [date(2024, 1, 2), date(2024, 1, 3)])
    _insert_stock(
        tmp_engine, "2317", "鴻海", [date(2024, 1, 2), date(2024, 1, 3), date(2024, 1, 4)]
    )
    _insert_stock(tmp_engine, "2454", "聯發科", [date(2024, 1, 2)])
    tools.configure(tmp_engine)

    payload = await list_symbols()

    assert [s["symbol"] for s in payload["symbols"]] == ["2317", "2330", "2454"]
    by_symbol = {s["symbol"]: s for s in payload["symbols"]}
    assert by_symbol["2317"]["bar_count"] == 3
    assert by_symbol["2330"]["bar_count"] == 2
    assert by_symbol["2454"]["bar_count"] == 1
    assert by_symbol["2330"]["first_date"] == "2024-01-02"
    assert by_symbol["2330"]["last_date"] == "2024-01-03"
    assert by_symbol["2330"]["company_name"] == "台積電"
    assert payload["record_count"] == 3


async def test_list_symbols_empty_universe(tmp_engine):
    METADATA.create_all(tmp_engine)
    tools.configure(tmp_engine)

    payload = await list_symbols()

    assert payload["symbols"] == []
    assert payload["record_count"] == 0


async def test_list_symbols_broken_engine_returns_error_dict(tmp_engine):
    # Engine without schema: read fails → error dict, never raises.
    tools.configure(tmp_engine)

    payload = await list_symbols()

    assert payload["status"] == "error"
    assert isinstance(payload["error"], str) and payload["error"]


async def test_list_symbols_not_configured_returns_error_dict():
    payload = await list_symbols()
    assert payload["status"] == "error"
    assert "configure(engine) was not called" in payload["error"]


def test_register_tools_explicit_name_and_read_only():
    registrar = _FakeRegistrar()
    register_tools(registrar)
    assert "market_data_list_symbols" in registrar.tools
    _fn, annotations = registrar.tools["market_data_list_symbols"]
    assert annotations == {"read_only_hint": True}
