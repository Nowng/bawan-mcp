"""Tool-layer tests for the two Phase 1b price-history MCP tools.

Offline only: fake service/provider/calendar, no live API. Covers the maverick
``tools.py`` contract — payload shape, D3 inclusive-window provider call args,
whole-batch vs per-ticker error semantics, batch limit, registration names,
and the empty-history (pre-listing / empty-universe) path.
"""

from datetime import UTC, date, datetime
from unittest.mock import AsyncMock

import pandas as pd
import pytest

from bawan.market_data.history import price_history as tools
from bawan.market_data.history.price_history import (
    get_price_history,
    get_price_history_batch,
    register_tools,
)
from bawan.market_data.services.price_history import PriceHistoryService
from bawan.platform.config import DatabaseSettings
from bawan.platform.db import create_engine_from_settings
from tests.market_data.test_price_history_refresh import DAYS, bars


class FakeService:
    """Records the exact (symbol, start, end) the tool layer forwards."""

    def __init__(self, frame=None, fail_for=()):
        self.calls: list[tuple[str, date | None, date | None]] = []
        self._frame = frame if frame is not None else bars(days=DAYS, value=100)
        self._fail_for = set(fail_for)

    async def get_price_history(self, symbol, start, end):
        self.calls.append((symbol, start, end))
        if symbol in self._fail_for:
            raise RuntimeError(f"no history for {symbol}")
        return self._frame


def business_day_calendar(start, end):
    return [d.date() for d in pd.date_range(start, end, freq="B")]


@pytest.fixture
def tmp_engine(tmp_path):
    engine = create_engine_from_settings(DatabaseSettings(url=f"sqlite:///{tmp_path}/tools.db"))
    yield engine
    engine.dispose()


async def test_not_configured_returns_error_dict():
    # conftest resets _service before every test; both tools must degrade to
    # error dicts rather than raising.
    single = await get_price_history("2330")
    batch = await get_price_history_batch(["2330"])
    for payload in (single, batch):
        assert payload["status"] == "error"
        assert "configure(service) was not called" in payload["error"]


async def test_success_payload_shape_and_d3_call_args():
    fake = FakeService()
    tools.configure(fake)
    result = await get_price_history("2330", "2026-07-13", "2026-07-17")
    assert result["status"] == "success"
    assert result["ticker"] == "2330"
    assert result["record_count"] == len(DAYS)
    # split-orient frame payload keys
    assert {"columns", "data", "index"} <= set(result)
    assert result["columns"][:2] == ["Open", "High"]
    # D3: the provider receives the SAME window — end inclusive, no +1d.
    assert fake.calls == [("2330", date(2026, 7, 13), date(2026, 7, 17))]


async def test_service_exception_becomes_error_dict():
    tools.configure(FakeService(fail_for={"2330"}))
    result = await get_price_history("2330")
    assert result == {"status": "error", "error": "no history for 2330"}


async def test_batch_invalid_date_fails_whole_batch():
    fake = FakeService()
    tools.configure(fake)
    result = await get_price_history_batch(
        ["2330", "2317"], start_date="not-a-date", end_date="2026-07-17"
    )
    assert result["status"] == "error"
    assert "not-a-date" in result["error"]
    assert fake.calls == []


async def test_batch_over_limit_fails_whole_batch():
    fake = FakeService()
    tools.configure(fake)
    tickers = [f"{600000 + i}" for i in range(tools._HISTORY_BATCH_MAX + 1)]
    result = await get_price_history_batch(tickers)
    assert result["status"] == "error"
    assert result["error"] == (
        f"Too many tickers: {tools._HISTORY_BATCH_MAX + 1} "
        f"exceeds the batch limit of {tools._HISTORY_BATCH_MAX}"
    )
    assert fake.calls == []


async def test_batch_isolates_per_ticker_failures():
    fake = FakeService(fail_for={"2317"})
    tools.configure(fake)
    result = await get_price_history_batch(["2330", "2317", "2454"], "2026-07-13", "2026-07-17")
    assert result["status"] == "success"
    assert result["tickers"] == ["2330", "2317", "2454"]
    assert result["success_count"] == 2
    assert result["error_count"] == 1
    assert result["results"]["2330"]["status"] == "success"
    assert result["results"]["2317"] == {
        "status": "error",
        "error": "no history for 2317",
    }
    assert result["results"]["2454"]["status"] == "success"


async def test_empty_frame_payload_is_success_with_zero_records():
    # Pre-listing / empty-universe path: an empty frame is a valid success.
    empty = bars(days=DAYS, value=100).iloc[0:0]
    tools.configure(FakeService(frame=empty))
    result = await get_price_history("2330", "2026-07-13", "2026-07-17")
    assert result["status"] == "success"
    assert result["record_count"] == 0


async def test_register_tools_names_and_annotations():
    class FakeRegistrar:
        def __init__(self):
            self.registered: list[tuple[str, dict, object]] = []

        def tool(self, **kwargs):
            def decorate(fn):
                self.registered.append((kwargs.get("name"), kwargs.get("annotations"), fn))
                return fn

            return decorate

    registrar = FakeRegistrar()
    register_tools(registrar)
    assert [name for name, _, _ in registrar.registered] == [
        "market_data_get_price_history",
        "market_data_get_price_history_batch",
    ]
    assert all(
        annotations == {"read_only_hint": True} for _, annotations, _ in registrar.registered
    )
    assert [fn for _, _, fn in registrar.registered] == [
        get_price_history,
        get_price_history_batch,
    ]


async def test_end_to_end_through_real_service(tmp_engine):
    """Tool → real PriceHistoryService → fake provider, D3 args exact."""
    provider = AsyncMock()
    provider.get_price_history.return_value = bars(days=DAYS, value=50)
    service = PriceHistoryService(
        tmp_engine,
        provider,
        calendar=business_day_calendar,
        clock=lambda: datetime(2026, 7, 18, 12, tzinfo=UTC),
    )
    tools.configure(service)
    result = await get_price_history("2330", "2026-07-13", "2026-07-17")
    assert result["status"] == "success"
    assert result["record_count"] == len(DAYS)
    assert result["data"][-1][3] == 50  # split-orient Close column
    # D3: provider called with the SAME window, end inclusive.
    provider.get_price_history.assert_awaited_once_with(
        "2330", date(2026, 7, 13), date(2026, 7, 17)
    )
    # Second call hits the cached path — provider still called exactly once.
    cached = await get_price_history("2330", "2026-07-13", "2026-07-17")
    assert cached["status"] == "success"
    assert cached["record_count"] == len(DAYS)
    provider.get_price_history.assert_awaited_once()
