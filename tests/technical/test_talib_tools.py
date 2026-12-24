"""Unit tests for the Phase 1a TA-Lib indicator engine tools (bawan/technical/talib_tools.py).

Offline only: a stub price-history source + synthetic OHLCV frames, no network. Covers
catalog content, compute happy paths, validation errors, and the absence contract
(TA-Lib missing → zero new tools + one warning, existing tools still registered).
"""

import asyncio
import logging
import sys

import numpy as np
import pandas as pd
import pytest
from fastmcp import FastMCP

from bawan.platform.registry import ToolRegistrar
from bawan.technical import talib_tools

from .parity_data import synthetic_ohlcv

pytestmark = pytest.mark.offline


class _StubSource:
    """PriceHistorySource stub returning a fixed synthetic frame."""

    def __init__(self, df: pd.DataFrame):
        self._df = df
        self.calls: list[tuple[str, object, object]] = []

    async def get_price_history(self, symbol, start, end):
        self.calls.append((symbol, start, end))
        return self._df


def _frame(n: int = 300) -> pd.DataFrame:
    d = synthetic_ohlcv(n)
    idx = pd.date_range("2024-01-02", periods=n, freq="B")
    return pd.DataFrame(
        {
            "Open": d["open"],
            "High": d["high"],
            "Low": d["low"],
            "Close": d["close"],
            "Volume": d["volume"],
        },
        index=idx,
    )


@pytest.fixture()
def source():
    """Configure talib_tools with a stub source; restore the module global afterwards."""
    original = talib_tools._source
    talib_tools.configure(_StubSource(_frame()))
    yield talib_tools._source
    talib_tools._source = original


# ---------------------------------------------------------------------------
# Availability + catalog
# ---------------------------------------------------------------------------


def test_talib_available_in_dev_venv():
    assert talib_tools.talib_available() is True


def test_catalog_lists_groups_curated_subset_and_ddof_policy(source):
    import talib

    payload = asyncio.run(talib_tools.technical_indicator_info())
    assert payload["status"] == "success"
    assert payload["talib_version"] == talib.__version__
    assert "ddof=0" in payload["ddof_policy"]
    assert payload["curated_count"] == len(talib_tools._SPECS)

    # Groups mirror talib.get_function_groups() exactly.
    assert set(payload["groups"]) == set(talib.get_function_groups())

    # Every curated function is flagged, with inputs/outputs/defaults/min_bars.
    for name, spec in talib_tools._SPECS.items():
        entry = payload["functions"][name]
        assert entry["curated"] is True
        assert entry["inputs"] == list(spec.inputs)
        assert entry["outputs"] == list(spec.outputs)
        assert entry["defaults"] == spec.defaults
        assert entry["min_bars"] == spec.warmup(dict(spec.defaults)) >= 2
        assert entry["group"] in payload["groups"]

    # Non-curated TA-Lib functions are listed but not computed.
    non_curated = [n for n, e in payload["functions"].items() if not e["curated"]]
    assert non_curated and all(n not in talib_tools._SPECS for n in non_curated)


def test_catalog_group_filter_and_unknown_group(source):
    payload = asyncio.run(talib_tools.technical_indicator_info(group="Momentum Indicators"))
    assert payload["status"] == "success"
    assert set(payload["groups"]) == {"Momentum Indicators"}
    assert all(e["group"] == "Momentum Indicators" for e in payload["functions"].values())

    bad = asyncio.run(talib_tools.technical_indicator_info(group="NoSuchGroup"))
    assert bad["status"] == "error"
    assert "unknown group" in bad["error"]


# ---------------------------------------------------------------------------
# Compute happy paths
# ---------------------------------------------------------------------------


def test_compute_rsi_happy_path(source):
    payload = asyncio.run(talib_tools.technical_compute_indicator("2330", "RSI"))
    assert payload["status"] == "success"
    assert payload["ticker"] == "2330"
    assert payload["indicator"] == "RSI"
    assert payload["params"] == {"timeperiod": 14}
    assert payload["bar_count"] == 300
    assert set(payload["series"]) == {"rsi"}
    assert len(payload["series"]["rsi"]) == 300
    assert len(payload["dates"]) == 300
    # RSI(14): first 14 bars are warmup nulls, rest are finite and in (0, 100).
    values = payload["series"]["rsi"]
    assert all(v is None for v in values[:14])
    assert all(isinstance(v, float) and 0.0 < v < 100.0 for v in values[14:] if v is not None)
    assert payload["first_valid"]["rsi"] == payload["dates"][14]


def test_compute_bbands_multi_output_with_ddof0_bands(source):
    payload = asyncio.run(talib_tools.technical_compute_indicator("2330", "bbands"))
    assert payload["status"] == "success"
    assert set(payload["series"]) == {"upper", "middle", "lower"}
    upper, middle, lower = (
        payload["series"]["upper"],
        payload["series"]["middle"],
        payload["series"]["lower"],
    )
    assert len(upper) == 300
    # First 19 bars warmup; after that bands are symmetric around the middle.
    for i in range(19, 300):
        assert upper[i] - middle[i] == pytest.approx(middle[i] - lower[i], abs=1e-9)


def test_compute_stoch_multi_output(source):
    payload = asyncio.run(talib_tools.technical_compute_indicator("2330", "STOCH"))
    assert payload["status"] == "success"
    assert set(payload["series"]) == {"slowk", "slowd"}
    assert payload["params"] == {"fastk_period": 14, "slowk_period": 3, "slowd_period": 3}
    values = [v for v in payload["series"]["slowk"] if v is not None]
    assert values and all(0.0 <= v <= 100.0 for v in values)


def test_compute_period_override_shifts_warmup(source):
    payload = asyncio.run(talib_tools.technical_compute_indicator("2330", "RSI", period=7))
    assert payload["status"] == "success"
    assert payload["params"] == {"timeperiod": 7}
    values = payload["series"]["rsi"]
    assert values[6] is None and values[7] is not None
    assert payload["first_valid"]["rsi"] == payload["dates"][7]


def test_compute_fetch_window_floors_at_400_calendar_days(source):
    asyncio.run(talib_tools.technical_compute_indicator("2330", "RSI", days=10))
    _, start, end = source.calls[-1]
    assert (end - start).days >= 400


# ---------------------------------------------------------------------------
# Validation errors
# ---------------------------------------------------------------------------


def test_compute_error_unknown_indicator(source):
    payload = asyncio.run(talib_tools.technical_compute_indicator("2330", "NOPE"))
    assert payload["status"] == "error"
    assert "unknown indicator" in payload["error"]


def test_compute_error_parameter_not_applicable(source):
    payload = asyncio.run(talib_tools.technical_compute_indicator("2330", "OBV", period=5))
    assert payload["status"] == "error"
    assert "not applicable" in payload["error"]


def test_compute_error_invalid_period(source):
    payload = asyncio.run(talib_tools.technical_compute_indicator("2330", "RSI", period=0))
    assert payload["status"] == "error"
    assert "must be >= 1" in payload["error"]


def test_compute_error_empty_frame():
    original = talib_tools._source
    talib_tools.configure(_StubSource(pd.DataFrame()))
    try:
        payload = asyncio.run(talib_tools.technical_compute_indicator("9999", "RSI"))
    finally:
        talib_tools._source = original
    assert payload["status"] == "error"
    assert "no price history" in payload["error"]


def test_compute_error_insufficient_warmup():
    original = talib_tools._source
    talib_tools.configure(_StubSource(_frame(5)))
    try:
        payload = asyncio.run(talib_tools.technical_compute_indicator("2330", "RSI"))
    finally:
        talib_tools._source = original
    assert payload["status"] == "error"
    assert "insufficient history" in payload["error"]


def test_compute_error_non_finite_price():
    df = _frame()
    df.loc[df.index[5], "Close"] = np.nan
    original = talib_tools._source
    talib_tools.configure(_StubSource(df))
    try:
        payload = asyncio.run(talib_tools.technical_compute_indicator("2330", "RSI"))
    finally:
        talib_tools._source = original
    assert payload["status"] == "error"
    assert "non-finite" in payload["error"]


def test_compute_error_missing_column():
    df = _frame().drop(columns=["Volume"])
    original = talib_tools._source
    talib_tools.configure(_StubSource(df))
    try:
        payload = asyncio.run(talib_tools.technical_compute_indicator("2330", "OBV"))
    finally:
        talib_tools._source = original
    assert payload["status"] == "error"
    assert "missing column" in payload["error"]


def test_compute_requires_configure():
    original = talib_tools._source
    talib_tools._source = None
    try:
        payload = asyncio.run(talib_tools.technical_compute_indicator("2330", "RSI"))
    finally:
        talib_tools._source = original
    assert payload["status"] == "error"
    assert "configure" in payload["error"]


# ---------------------------------------------------------------------------
# Absence contract (mirror backtest/research): no TA-Lib → zero tools + one warning
# ---------------------------------------------------------------------------


def test_absence_contract_no_talib_monkeypatched(source, monkeypatch, caplog):
    # sys.modules["talib"] = None makes `import talib` raise ImportError.
    monkeypatch.setitem(sys.modules, "talib", None)
    assert talib_tools.talib_available() is False

    from bawan.technical import register_tools

    class _FakeClient:  # register_tools never calls it; adapters only store it
        pass

    mcp = FastMCP("test")
    with caplog.at_level(logging.WARNING, logger="bawan.technical"):
        register_tools(ToolRegistrar(mcp), client=_FakeClient())

    names = {tool.name for tool in asyncio.run(mcp.list_tools())}
    assert names == {
        "get_adjusted_price_history",
        "get_technical_indicators",
        "technical_get_rsi_analysis",
        "technical_get_macd_analysis",
        "technical_get_support_resistance",
        "technical_get_full_technical_analysis",
        "technical_detect_patterns",
        "technical_resample",
    }
    warnings = [r for r in caplog.records if r.levelno >= logging.WARNING]
    assert len(warnings) == 1
    assert "TA-Lib" in warnings[0].getMessage()
