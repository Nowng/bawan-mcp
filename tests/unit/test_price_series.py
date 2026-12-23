"""Unit tests for the P2a C2 price-series domain service.

Faithful-port coverage of ``bawan/market_data/services/price_series.py`` against
``TWSEMCPServer/services/price_series.py``. The service assembles a daily OHLCV bar series for
one listed/OTC stock (listed = TWSE STOCK_DAY shares, OTC = TPEx tradingStock lots ×1000),
fetches ex-rights/ex-dividend events, and backward-adjusts (還原權息) prices by the
reference/close-before factor. It is a NON-tool domain helper. The B3/B4 gateway functions are
patched at the service-module namespace so no network is touched (the autouse ``block_network``
fixture would fail any real call anyway); the pure functions (``months_back`` / ``adjust_bars`` /
``_scaled`` / ``ExRightEvent.factor``) need no client at all.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from bawan.market_data.services import price_series as ps
from bawan.market_data.services.price_series import (
    LISTED,
    OTC,
    Bar,
    ExRightEvent,
    _scaled,
    adjust_bars,
    fetch_daily_bars,
    fetch_exright_events,
    months_back,
)
from bawan.sources.tpex.ex_daily_q import OtcExRightReport, OtcExRightResult
from bawan.sources.tpex.trading_stock import TradingStockMonth, TradingStockRow
from bawan.sources.twse.stock_day import StockDayMonth, StockDayRow
from bawan.sources.twse.twt49u import ExRightReport, ExRightResult

# --------------------------------------------------------------------------- canned fixtures


def _stock_day_month(y: int, m: int, name: str = "台積電") -> StockDayMonth:
    rows = [
        StockDayRow(day=date(y, m, 5), volume=1000, value=100000,
                    open=Decimal("100.00"), high=Decimal("105.00"), low=Decimal("95.00"),
                    close=Decimal("100.00"), change=" 0.00", transactions=10),
        StockDayRow(day=date(y, m, 6), volume=2000, value=200000,
                    open=Decimal("101.00"), high=Decimal("106.00"), low=Decimal("96.00"),
                    close=Decimal("101.00"), change="+1.00", transactions=20),
    ]
    return StockDayMonth(code="2330", name=name, title="個股日報表", rows=rows)


def _trading_stock_month(y: int, m: int, name: str = "幻境") -> TradingStockMonth:
    rows = [
        TradingStockRow(day=date(y, m, 5), lots=10, value_thousands=1000,
                        open=Decimal("100.00"), high=Decimal("105.00"), low=Decimal("95.00"),
                        close=Decimal("100.00"), change="0.00", transactions=10),
    ]
    return TradingStockMonth(code="6488", name=name, rows=rows)


def _exright_result(day, code, close_before, reference, kind="除息") -> ExRightResult:
    return ExRightResult(
        day=day, code=code, name="台積電",
        close_before=None if close_before is None else Decimal(str(close_before)),
        reference=None if reference is None else Decimal(str(reference)),
        rights_and_dividend=None, kind=kind, limit_up=None, limit_down=None,
        opening_reference=None, ex_dividend_reference=None, nav_per_share="", eps="",
    )


def _otc_exright_result(day, code, close_before, reference, kind="除息") -> OtcExRightResult:
    return OtcExRightResult(
        day=day, code=code, name="幻境",
        close_before=None if close_before is None else Decimal(str(close_before)),
        reference=None if reference is None else Decimal(str(reference)),
        rights=None, dividend=None, kind=kind, limit_up=None, limit_down=None,
        opening_reference=None, cash_dividend=None, stock_dividend=None,
        cash_capital_shares=None, cash_capital_price=None,
    )


class _FakeClient:
    """Minimal stand-in: every gateway the service touches is patched, so the client is never used."""


# --------------------------------------------------------------------------- months_back (pure)


def test_months_back_window_oldest_first():
    assert months_back(3, end=date(2026, 3, 15)) == [(2026, 1), (2026, 2), (2026, 3)]


def test_months_back_crosses_year_boundary():
    assert months_back(2, end=date(2026, 1, 10)) == [(2025, 12), (2026, 1)]


def test_months_back_defaults_to_today():
    out = months_back(4)
    assert len(out) == 4
    assert out == sorted(out)  # oldest first
    assert all(1 <= m <= 12 for _, m in out)


# --------------------------------------------------------------------------- adjust_bars / _scaled (pure — the C2 risk)


def test_exright_event_factor():
    assert ExRightEvent(date(2026, 6, 1), 100.0, 90.0, "除息").factor == pytest.approx(0.9)


def test_scaled_none_passthrough_and_rounding():
    assert _scaled(None, 0.9) is None
    assert _scaled(100.0, 0.9) == 90.0
    assert _scaled(10.0, 0.33333) == pytest.approx(3.3333)  # round to 4 decimals


def test_adjust_bars_scales_only_bars_before_exdate():
    event = ExRightEvent(day=date(2026, 6, 1), close_before=100.0, reference=90.0, kind="除息")
    before = Bar(date(2026, 5, 30), 100.0, 105.0, 95.0, 100.0, 1000.0)
    on_date = Bar(date(2026, 6, 1), 90.0, 92.0, 88.0, 90.0, 2000.0)
    out = adjust_bars([before, on_date], [event])
    # bar before ex-date: OHLC ×0.9, volume untouched
    assert out[0].open == pytest.approx(90.0)
    assert out[0].high == pytest.approx(94.5)
    assert out[0].low == pytest.approx(85.5)
    assert out[0].close == pytest.approx(90.0)
    assert out[0].volume == 1000.0
    # bar ON the ex-date is unchanged (b.day < e.day is False) and returned as-is
    assert out[1] is on_date


def test_adjust_bars_compounds_multiple_events():
    e_june = ExRightEvent(date(2026, 6, 1), 100.0, 90.0, "除息")   # factor 0.9
    e_march = ExRightEvent(date(2026, 3, 1), 90.0, 81.0, "除息")    # factor 0.9
    bar = Bar(date(2026, 1, 15), 90.0, None, None, 90.0, 500.0)      # before both events
    out = adjust_bars([bar], [e_june, e_march])
    assert out[0].close == pytest.approx(90.0 * 0.9 * 0.9)  # 72.9
    assert out[0].open == pytest.approx(72.9)  # open was 90.0 → adjusted too
    assert out[0].high is None  # None passes through _scaled
    assert out[0].low is None


def test_adjust_bars_no_events_is_identity():
    bars = [Bar(date(2026, 5, 30), 100.0, 105.0, 95.0, 100.0, 1000.0)]
    assert adjust_bars(bars, []) == bars


# --------------------------------------------------------------------------- fetch_daily_bars (patched gateways)


def test_fetch_daily_bars_detects_listed_and_sorts():
    canned = {(2026, 2): _stock_day_month(2026, 2), (2026, 3): _stock_day_month(2026, 3)}
    with patch.object(ps, "stock_day_month", side_effect=lambda c, code, y, m: canned.get((y, m))), \
            patch.object(ps, "trading_stock_month", return_value=None):
        market, name, bars = fetch_daily_bars(_FakeClient(), "2330", [(2026, 2), (2026, 3)])
    assert market == LISTED
    assert name == "台積電"
    assert [b.day for b in bars] == [date(2026, 2, 5), date(2026, 2, 6), date(2026, 3, 5), date(2026, 3, 6)]
    assert bars[0].close == 100.0
    assert bars[0].volume == 1000.0  # listed volume is shares (no ×1000)


def test_fetch_daily_bars_otc_lots_become_shares():
    canned = {(2026, 3): _trading_stock_month(2026, 3)}
    with patch.object(ps, "stock_day_month", return_value=None), \
            patch.object(ps, "trading_stock_month", side_effect=lambda c, code, y, m: canned.get((y, m))):
        market, name, bars = fetch_daily_bars(_FakeClient(), "6488", [(2026, 3)])
    assert market == OTC
    assert name == "幻境"
    assert bars[0].volume == 10000.0  # 10 lots × 1000


def test_fetch_daily_bars_prefers_listed_when_both_trade():
    """Detection tries listed first for the newest month; a listed hit wins even if OTC also trades."""
    with patch.object(ps, "stock_day_month", return_value=_stock_day_month(2026, 3)), \
            patch.object(ps, "trading_stock_month", return_value=_trading_stock_month(2026, 3)):
        market, _, bars = fetch_daily_bars(_FakeClient(), "2330", [(2026, 3)])
    assert market == LISTED
    assert bars[0].volume == 1000.0  # listed shares, not OTC lots×1000


def test_fetch_daily_bars_no_market_returns_empty():
    with patch.object(ps, "stock_day_month", return_value=None), \
            patch.object(ps, "trading_stock_month", return_value=None):
        market, name, bars = fetch_daily_bars(_FakeClient(), "9999", [(2026, 3)])
    assert (market, name, bars) == (None, "", [])


# --------------------------------------------------------------------------- fetch_exright_events (patched gateways)


def test_fetch_exright_events_listed_filters_and_sorts():
    results = [
        _exright_result(date(2026, 6, 1), "2330", 100.0, 90.0),
        _exright_result(date(2026, 3, 1), "2330", 90.0, 81.0),
        _exright_result(date(2026, 6, 1), "9999", 50.0, 45.0),   # other code → filtered out
        _exright_result(date(2026, 4, 1), "2330", None, 80.0),   # close_before None → skipped
    ]
    with patch.object(ps, "exright_results", return_value=ExRightReport(stat="OK", results=results)):
        events = fetch_exright_events(_FakeClient(), LISTED, "2330", date(2026, 1, 1), date(2026, 12, 31))
    assert [e.day for e in events] == [date(2026, 3, 1), date(2026, 6, 1)]  # sorted by day
    assert events[0].factor == pytest.approx(0.9)  # 81/90
    assert events[1].factor == pytest.approx(0.9)  # 90/100


def test_fetch_exright_events_otc():
    results = [_otc_exright_result(date(2026, 6, 1), "6488", 80.0, 72.0)]
    report = OtcExRightReport(stat="ok", period="20260101~20261231", results=results)
    with patch.object(ps, "otc_exright_results", return_value=report):
        events = fetch_exright_events(_FakeClient(), OTC, "6488", date(2026, 1, 1), date(2026, 12, 31))
    assert len(events) == 1
    assert events[0].factor == pytest.approx(0.9)  # 72/80


# --------------------------------------------------------------------------- done-criteria


def test_service_module_is_not_a_tool():
    """C2 Done-criteria: the service is a domain helper, never an MCP tool module."""
    assert not hasattr(ps, "register_tools")
