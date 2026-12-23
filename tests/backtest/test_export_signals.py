"""Tests for the signal→factor bridge (RD-Agent B2 port): the
`backtesting_export_signals` tool and `BacktestingService.export_signals`.

Contract (design §B2): records are ``[{"ticker": symbol, "date":
"YYYY-MM-DD", "value": 1.0|0.0}]`` -- value comes from the entries signal
as-is (1 on entry bars, 0 otherwise), warmup NaN coerces to 0.0, and the
shape matches the factor-domain consumers (`factor_ic` /
`factor_quantile_returns` / `factor_turnover`).
"""
import math
import re

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("vectorbt")
pytest.importorskip("sklearn")

from fastmcp import FastMCP

from bawan.backtest import tools
from bawan.backtest.service import BacktestingService

FRAME_LEN = 80


class StubMarketData:
    """Async fake matching `MarketDataService.get_price_history`'s surface
    (mirrors `test_service.py`'s stub): returns a fixed frame per call."""

    def __init__(self, frame: pd.DataFrame) -> None:
        self._frame = frame

    async def get_price_history(self, symbol, start=None, end=None):
        return self._frame


def _make_frame(n: int = FRAME_LEN, seed: int = 7) -> pd.DataFrame:
    """Deterministic Title-cased OHLCV frame (casing deliberate: exercises
    `_fetch_frame`'s lowercasing step, matching real market-data output)."""
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(start="2023-01-02", periods=n)
    returns = rng.normal(0.0004, 0.015, n)
    close = 100 * np.cumprod(1 + returns)
    open_ = close * rng.uniform(0.99, 1.01, n)
    high = np.maximum(close, open_) * rng.uniform(1.0, 1.02, n)
    low = np.minimum(close, open_) * rng.uniform(0.98, 1.0, n)
    volume = rng.integers(1_000_000, 5_000_000, n)
    return pd.DataFrame(
        {"Open": open_, "High": high, "Low": low, "Close": close, "Volume": volume},
        index=dates,
    )


@pytest.fixture(scope="module")
def service() -> BacktestingService:
    return BacktestingService(StubMarketData(_make_frame()))


@pytest.fixture(autouse=True)
def configured():
    tools.configure(BacktestingService(StubMarketData(_make_frame())))
    yield
    tools.configure(None)


async def test_service_records_shape_dates_and_values(service):
    records = await service.export_signals(
        "2330", strategy="sma_cross", fast_period=5, slow_period=20,
    )
    assert len(records) == FRAME_LEN
    for rec in records:
        assert set(rec) == {"ticker", "date", "value"}
        assert rec["ticker"] == "2330"
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", rec["date"])
        assert isinstance(rec["value"], float)
        assert rec["value"] in (0.0, 1.0)
    # The signal must actually fire somewhere in the window (not all flat).
    assert any(rec["value"] == 1.0 for rec in records)


async def test_service_warmup_rows_are_zero_float_not_nan(service):
    records = await service.export_signals(
        "2330", strategy="sma_cross", fast_period=5, slow_period=20,
    )
    # First slow_period-1 bars are SMA warmup: value must be 0.0 (float),
    # never NaN -- the factor consumers choke on NaN.
    for rec in records[:19]:
        assert not math.isnan(rec["value"])
        assert rec["value"] == 0.0


async def test_service_unknown_strategy_raises(service):
    with pytest.raises(ValueError):
        await service.export_signals("2330", strategy="not_a_strategy")


async def test_tool_success_payload():
    result = await tools.backtesting_export_signals(
        "2330", strategy="sma_cross", fast_period=5, slow_period=20,
    )
    assert result["status"] == "success"
    assert result["record_count"] == FRAME_LEN
    assert set(result["records"][0]) == {"ticker", "date", "value"}


async def test_tool_unknown_strategy_error_dict():
    result = await tools.backtesting_export_signals("2330", strategy="nope")
    assert result["status"] == "error"
    assert "error" in result


async def test_tool_not_registered_without_extra(monkeypatch):
    monkeypatch.setattr(tools, "_backtesting_extra_available", lambda: False)
    mcp = FastMCP("test")

    tools.register(mcp)

    registered = await mcp.list_tools()
    assert "backtesting_export_signals" not in {t.name for t in registered}
