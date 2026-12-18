"""Unit tests for the §2C resample stack.

Offline only: hand-built OHLCV fixtures + a stub price-history source, no
network. Covers the pure ``resample_ohlcv`` helper (aggregation semantics,
freq whitelist, empty-frame/missing-column errors), the
``TechnicalService.get_resample`` fetch seam, and the
``technical_resample`` tool payload (success/error shapes).
"""

from datetime import date, timedelta

import pandas as pd
import pytest

from bawan.technical import resample_tools
from bawan.technical.resample import resample_ohlcv
from bawan.technical.service import TechnicalService

pytestmark = pytest.mark.offline


# ---------------------------------------------------------------------------
# fixtures: hand-computed daily frames
# ---------------------------------------------------------------------------


def _weekly_source_frame() -> pd.DataFrame:
    """Three trading weeks (2024-01-01..26) with a data-free gap week.

    Hand-computed weekly buckets (pandas "W" = W-SUN, labeled by week end):
      2024-01-07: O=10 H=19 L=9  C=18 V=1500
      2024-01-14: O=20 H=29 L=19 C=28 V=15000
      2024-01-21: (no trading days → dropped)
      2024-01-28: O=30 H=39 L=29 C=38 V=150
    """
    dates = pd.to_datetime(
        [
            "2024-01-01",
            "2024-01-02",
            "2024-01-03",
            "2024-01-04",
            "2024-01-05",
            "2024-01-08",
            "2024-01-09",
            "2024-01-10",
            "2024-01-11",
            "2024-01-12",
            "2024-01-22",
            "2024-01-23",
            "2024-01-24",
            "2024-01-25",
            "2024-01-26",
        ]
    )
    return pd.DataFrame(
        {
            "Open": [10, 11, 12, 13, 14, 20, 21, 22, 23, 24, 30, 31, 32, 33, 34],
            "High": [15, 16, 17, 18, 19, 25, 26, 27, 28, 29, 35, 36, 37, 38, 39],
            "Low": [9, 10, 11, 12, 13, 19, 20, 21, 22, 23, 29, 30, 31, 32, 33],
            "Close": [14, 15, 16, 17, 18, 24, 25, 26, 27, 28, 34, 35, 36, 37, 38],
            "Volume": [100, 200, 300, 400, 500, 1000, 2000, 3000, 4000, 5000, 10, 20, 30, 40, 50],
        },
        index=dates,
    )


def _monthly_source_frame() -> pd.DataFrame:
    """Two trading months (Jan/Feb 2024), hand-computed ME buckets.

    2024-01-31: O=10 H=16 L=9  C=15 V=300
    2024-02-29: O=20 H=26 L=19 C=25 V=3000
    """
    dates = pd.to_datetime(["2024-01-02", "2024-01-03", "2024-02-01", "2024-02-02"])
    return pd.DataFrame(
        {
            "Open": [10, 11, 20, 21],
            "High": [15, 16, 25, 26],
            "Low": [9, 10, 19, 20],
            "Close": [14, 15, 24, 25],
            "Volume": [100, 200, 1000, 2000],
        },
        index=dates,
    )


# ---------------------------------------------------------------------------
# resample_ohlcv: aggregation semantics
# ---------------------------------------------------------------------------


def test_weekly_aggregation_matches_hand_computed_buckets():
    out = resample_ohlcv(_weekly_source_frame(), "W")

    assert list(out.index.strftime("%Y-%m-%d")) == [
        "2024-01-07",
        "2024-01-14",
        "2024-01-28",
    ]
    assert list(out["Open"]) == [10, 20, 30]
    assert list(out["High"]) == [19, 29, 39]
    assert list(out["Low"]) == [9, 19, 29]
    assert list(out["Close"]) == [18, 28, 38]
    assert list(out["Volume"]) == [1500, 15000, 150]


def test_monthly_aggregation_matches_hand_computed_buckets():
    out = resample_ohlcv(_monthly_source_frame(), "ME")

    assert list(out.index.strftime("%Y-%m-%d")) == ["2024-01-31", "2024-02-29"]
    assert list(out["Open"]) == [10, 20]
    assert list(out["High"]) == [16, 26]
    assert list(out["Low"]) == [9, 19]
    assert list(out["Close"]) == [15, 25]
    assert list(out["Volume"]) == [300, 3000]


def test_gap_week_with_no_trading_days_is_dropped():
    out = resample_ohlcv(_weekly_source_frame(), "W")
    # The 2024-01-15..21 bucket (label 2024-01-21) has no trading days and
    # must not appear as an all-NaN row.
    assert "2024-01-21" not in set(out.index.strftime("%Y-%m-%d"))
    assert not out.isna().any().any()


def test_extra_columns_are_ignored():
    frame = _monthly_source_frame()
    frame["RSI_14"] = 50.0  # e.g. a frame that already carries indicators
    out = resample_ohlcv(frame, "ME")
    assert list(out.columns) == ["Open", "High", "Low", "Close", "Volume"]
    assert len(out) == 2


# ---------------------------------------------------------------------------
# resample_ohlcv: validation errors
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("freq", ["M", "D", "5min", "Q", "weekly"])
def test_unsupported_freq_raises_listing_whitelist(freq):
    with pytest.raises(ValueError, match="W, ME") as excinfo:
        resample_ohlcv(_monthly_source_frame(), freq)
    assert freq in str(excinfo.value)


def test_empty_frame_raises_value_error():
    empty = pd.DataFrame(
        columns=["Open", "High", "Low", "Close", "Volume"],
        index=pd.DatetimeIndex([], name="Datetime"),
    )
    with pytest.raises(ValueError, match="[Ee]mpty"):
        resample_ohlcv(empty, "W")


def test_missing_ohlcv_column_raises_listing_column():
    frame = _monthly_source_frame().drop(columns=["Volume"])
    with pytest.raises(ValueError, match="Volume"):
        resample_ohlcv(frame, "W")


# ---------------------------------------------------------------------------
# TechnicalService.get_resample: fetch seam
# ---------------------------------------------------------------------------


class _StubSource:
    """PriceHistorySource stub returning a fixed frame; records calls."""

    def __init__(self, df: pd.DataFrame):
        self._df = df
        self.calls: list[tuple[str, object, object]] = []

    async def get_price_history(self, symbol, start, end):
        self.calls.append((symbol, start, end))
        return self._df


def _service(source: _StubSource, **settings_kwargs) -> TechnicalService:
    from bawan.technical.config import TechnicalSettings

    settings = TechnicalSettings(**settings_kwargs) if settings_kwargs else None
    return TechnicalService(source, settings)  # ty: ignore[invalid-argument-type]


async def test_service_get_resample_passes_window_to_source():
    source = _StubSource(_weekly_source_frame())
    service = _service(source)

    out = await service.get_resample(
        "AAPL", "W", start_date=date(2024, 1, 1), end_date=date(2024, 1, 31)
    )

    assert source.calls == [("AAPL", date(2024, 1, 1), date(2024, 1, 31))]
    assert list(out.index.strftime("%Y-%m-%d")) == [
        "2024-01-07",
        "2024-01-14",
        "2024-01-28",
    ]


async def test_service_get_resample_default_window_uses_default_days():
    source = _StubSource(_weekly_source_frame())
    service = _service(source, default_days=100)

    await service.get_resample("AAPL", "W")

    assert len(source.calls) == 1
    symbol, start, end = source.calls[0]
    assert symbol == "AAPL"
    assert end == date.today()
    assert start == end - timedelta(days=100)


async def test_service_get_resample_propagates_invalid_freq():
    source = _StubSource(_monthly_source_frame())
    service = _service(source)

    with pytest.raises(ValueError, match="W, ME"):
        await service.get_resample("AAPL", "D")


async def test_service_get_resample_propagates_empty_frame_error():
    empty = pd.DataFrame(
        columns=["Open", "High", "Low", "Close", "Volume"],
        index=pd.DatetimeIndex([], name="Datetime"),
    )
    service = _service(_StubSource(empty))

    with pytest.raises(ValueError, match="[Ee]mpty"):
        await service.get_resample("AAPL", "W")


# ---------------------------------------------------------------------------
# technical_resample tool: payload shapes
# ---------------------------------------------------------------------------


@pytest.fixture()
def configured_tools():
    """Configure resample_tools with a real service over a stub source."""
    original = resample_tools._service
    resample_tools.configure(
        _service(_StubSource(_weekly_source_frame())),  # ty: ignore[invalid-argument-type]
    )
    yield resample_tools
    resample_tools._service = original


async def test_tool_success_payload(configured_tools):
    result = await configured_tools.technical_resample("aapl", "W")

    assert result["status"] == "success"
    assert result["symbol"] == "AAPL"
    assert result["freq"] == "W"
    assert result["count"] == 3
    bars = result["bars"]
    assert bars[0] == {
        "date": "2024-01-07",
        "open": 10.0,
        "high": 19.0,
        "low": 9.0,
        "close": 18.0,
        "volume": 1500,
    }
    assert bars[-1]["date"] == "2024-01-28"


async def test_tool_default_freq_is_weekly(configured_tools):
    result = await configured_tools.technical_resample("AAPL")
    assert result["status"] == "success"
    assert result["freq"] == "W"


async def test_tool_explicit_dates_round_trip(configured_tools):
    result = await configured_tools.technical_resample(
        "AAPL", "ME", start_date="2024-01-01", end_date="2024-01-31"
    )
    assert result["status"] == "success"
    assert result["freq"] == "ME"


async def test_tool_invalid_freq_returns_error_payload(configured_tools):
    result = await configured_tools.technical_resample("AAPL", "D")
    assert result["status"] == "error"
    assert "W, ME" in result["error"]


async def test_tool_unconfigured_returns_configure_error_payload():
    original = resample_tools._service
    resample_tools.configure(None)  # ty: ignore[invalid-argument-type]  # reset
    try:
        result = await resample_tools.technical_resample("AAPL")
    finally:
        resample_tools._service = original
    assert result["status"] == "error"
    assert "configure(service) was not called" in result["error"]


# ---------------------------------------------------------------------------
# register: attaches exactly one read-only tool
# ---------------------------------------------------------------------------


async def test_register_attaches_one_read_only_tool():
    from fastmcp import FastMCP

    from bawan.platform.registry import ToolRegistrar

    mcp = FastMCP("test")
    resample_tools.register(ToolRegistrar(mcp))

    registered = await mcp.list_tools()
    assert {tool.name for tool in registered} == {"technical_resample"}

    tool = await mcp.get_tool("technical_resample")
    assert tool.annotations is not None
    assert tool.annotations.read_only_hint is True
