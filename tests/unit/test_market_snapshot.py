"""Unit tests for the P2a C1 market-snapshot domain service.

Faithful-port coverage of ``bawan/market_data/services/market_snapshot.py`` against
``TWSEMCPServer/services/market_snapshot.py``. The service is a NON-tool domain helper: it
aggregates latest-day valuation + price snapshots for listed (TWSE) and OTC (TPEx) markets and
resolves two-digit industry codes. It is exercised here with the B3/B4 gateway functions patched
at the service-module namespace, so no network is touched (the autouse ``block_network`` fixture
would fail any real call anyway).
"""

from __future__ import annotations

from decimal import Decimal
from unittest.mock import patch

import pytest

from bawan.market_data.services import market_snapshot as ms
from bawan.market_data.services.market_snapshot import (
    LISTED,
    OTC,
    StockSnapshot,
    data_date_label,
    industry_members,
    industry_of,
    market_snapshot,
)
from bawan.sources.tpex.daily_quotes import OtcQuote, OtcQuoteDay
from bawan.sources.tpex.pe_qry_date import OtcValuation, OtcValuationReport
from bawan.sources.twse.bwibbu_d import Valuation, ValuationReport
from bawan.sources.twse.mi_index import QuoteTable, StockQuote


# --------------------------------------------------------------------------- canned fixtures


def _listed_valuation_report() -> ValuationReport:
    return ValuationReport(
        stat="OK",
        date="20261021",
        title="證券市場估值",
        valuations=[
            Valuation(
                code="2330",
                name="台積電",
                close=Decimal("950.00"),
                dividend_yield=Decimal("1.20"),
                dividend_year="114",
                pe=Decimal("25.30"),
                pb=Decimal("8.10"),
                fiscal="115/2",
            ),
        ],
    )


def _listed_quote_table(group: str = "全部", code: str = "2330", name: str = "台積電") -> QuoteTable:
    return QuoteTable(
        date="20261021",
        title="每日收盤行情",
        group=group,
        quotes=[
            StockQuote(
                code=code,
                name=name,
                volume=12_345_678,
                transactions=5_432,
                value=11_728_394_000,
                open=Decimal("940.00"),
                high=Decimal("955.00"),
                low=Decimal("935.00"),
                close=Decimal("950.00"),
                direction="+",
                change_points=Decimal("10.00"),
                pe=Decimal("25.30"),
            ),
        ],
    )


def _otc_valuation_report() -> OtcValuationReport:
    return OtcValuationReport(
        date="20261021",
        valuations=[
            OtcValuation(
                code="6488",
                name="幻境",
                pe=Decimal("15.20"),
                dividend_per_share=Decimal("3.50"),
                dividend_year="113",
                dividend_yield=Decimal("2.10"),
                pb=Decimal("3.20"),
                fiscal="113Q3",
            ),
        ],
    )


def _otc_quote_day(group: str = "", code: str = "6488", name: str = "幻境") -> OtcQuoteDay:
    return OtcQuoteDay(
        date="20261021",
        group=group,
        quotes=[
            OtcQuote(
                code=code,
                name=name,
                close=Decimal("80.50"),
                change="+0.23",
                open=Decimal("80.00"),
                high=Decimal("81.00"),
                low=Decimal("79.50"),
                volume=1_234,
                value=99_337,
                transactions=45,
                last_bid=Decimal("80.40"),
                last_ask=Decimal("80.60"),
            ),
        ],
    )


class _FakeClient:
    """Minimal stand-in for TWSEAPIClient: only industry_of touches it directly."""

    def __init__(self, company_data=None, tpex_profile=None):
        self._company_data = company_data or {}
        self._tpex_profile = tpex_profile or []

    def fetch_company_data(self, endpoint, *args, **kwargs):
        return self._company_data

    def fetch_json(self, url, *args, **kwargs):
        return self._tpex_profile


def _patch_gateways(listed_report, listed_table, otc_report, otc_day):
    """Patch the four B3/B4 gateway functions in the service module's namespace."""
    return (
        patch.object(ms, "valuation_ratios", return_value=listed_report),
        patch.object(ms, "stock_quotes", return_value=listed_table),
        patch.object(ms, "otc_valuation_ratios", return_value=otc_report),
        patch.object(ms, "otc_daily_quotes", return_value=otc_day),
    )


# --------------------------------------------------------------------------- market_snapshot


def test_market_snapshot_combines_listed_and_otc():
    p1, p2, p3, p4 = _patch_gateways(
        _listed_valuation_report(), _listed_quote_table(), _otc_valuation_report(), _otc_quote_day()
    )
    with p1, p2, p3, p4:
        snaps, days = market_snapshot(_FakeClient())

    assert set(snaps) == {"2330", "6488"}
    assert days == {LISTED: "20261021", OTC: "20261021"}

    tsmc = snaps["2330"]
    assert tsmc.market == LISTED
    assert tsmc.close == 950.0
    assert tsmc.pe == 25.30
    assert tsmc.pb == 8.10
    assert tsmc.dividend_yield == 1.20
    assert tsmc.dividend_year == "114"
    assert tsmc.fiscal == "115/2"
    assert tsmc.change == 10.0  # signed from StockQuote.change property
    assert tsmc.volume == 12_345_678

    htc = snaps["6488"]
    assert htc.market == OTC
    assert htc.close == 80.50
    assert htc.change == 0.23  # parsed from the published "+0.23" string
    assert htc.pe == 15.20


def test_market_snapshot_uses_valuation_date_for_prices():
    """Prices are fetched for the date the valuation actually served, not today."""
    captured = {}

    def fake_stock_quotes(client, select, date):
        captured["select"] = select
        captured["date"] = date
        return _listed_quote_table()

    with patch.object(ms, "valuation_ratios", return_value=_listed_valuation_report()), \
            patch.object(ms, "stock_quotes", side_effect=fake_stock_quotes), \
            patch.object(ms, "otc_valuation_ratios", return_value=_otc_valuation_report()), \
            patch.object(ms, "otc_daily_quotes", return_value=_otc_quote_day()):
        market_snapshot(_FakeClient())

    assert captured == {"select": "ALLBUT0999", "date": "20261021"}


def test_market_snapshot_marks_only_requested_market():
    with patch.object(ms, "valuation_ratios", return_value=_listed_valuation_report()), \
            patch.object(ms, "stock_quotes", return_value=_listed_quote_table()), \
            patch.object(ms, "otc_valuation_ratios") as otc_val, \
            patch.object(ms, "otc_daily_quotes") as otc_day:
        snaps, days = market_snapshot(_FakeClient(), markets=(LISTED,))

    assert set(snaps) == {"2330"}
    assert days == {LISTED: "20261021"}
    otc_val.assert_not_called()
    otc_day.assert_not_called()


def test_market_snapshot_change_pct():
    snap = StockSnapshot(code="2330", name="台積電", market=LISTED, close=110.0, change=10.0)
    # previous close = 110 - 10 = 100 → +10%
    assert snap.change_pct == pytest.approx(10.0)


def test_market_snapshot_change_pct_none_when_no_prior():
    assert StockSnapshot(code="x", name="x", market=LISTED, close=100.0, change=100.0).change_pct is None
    assert StockSnapshot(code="x", name="x", market=LISTED, close=None, change=10.0).change_pct is None
    assert StockSnapshot(code="x", name="x", market=LISTED, close=100.0).change_pct is None


def test_data_date_label():
    assert data_date_label({LISTED: "20261021", OTC: "20261021"}) == "上市 20261021、上櫃 20261021"
    assert data_date_label({LISTED: ""}) == "上市 ?"


# --------------------------------------------------------------------------- industry_of


def test_industry_of_from_listed_profile():
    client = _FakeClient(company_data={"產業別": " 24 ", "公司名稱": "台積電"})
    assert industry_of(client, "2330") == "24"


def test_industry_of_falls_back_to_tpex_table():
    client = _FakeClient(
        company_data={},  # listed profile has no 產業別
        tpex_profile=[
            {"SecuritiesCompanyCode": "6488", "SecuritiesIndustryCode": "27"},
            {"SecuritiesCompanyCode": "3665", "SecuritiesIndustryCode": "24"},
        ],
    )
    assert industry_of(client, "3665") == "24"


def test_industry_of_none_when_absent():
    client = _FakeClient(company_data={}, tpex_profile=[])
    assert industry_of(client, "9999") is None


# --------------------------------------------------------------------------- industry_members


def test_industry_members_merges_listed_and_otc():
    listed = _listed_quote_table(group="半導體業", code="2330", name="台積電")
    otc = _otc_quote_day(group="半導體", code="3443", name="創意")
    with patch.object(ms, "stock_quotes", return_value=listed), \
            patch.object(ms, "otc_daily_quotes", return_value=otc):
        name, codes = industry_members(_FakeClient(), "24")

    assert name == "半導體業"  # listed name wins
    assert codes == ["2330", "3443"]


def test_industry_members_otc_name_when_listed_empty():
    empty_listed = QuoteTable(date="20261021", title="", group="", quotes=[])
    otc = _otc_quote_day(group="電子通路業", code="3008", name="大立光")
    with patch.object(ms, "stock_quotes", return_value=empty_listed), \
            patch.object(ms, "otc_daily_quotes", return_value=otc):
        name, codes = industry_members(_FakeClient(), "26")

    assert name == "電子通路業"  # falls back to the OTC group name
    assert codes == ["3008"]


# --------------------------------------------------------------------------- done-criteria


def test_service_module_is_not_a_tool():
    """C1 Done-criteria: the service is a domain helper, never an MCP tool module."""
    assert not hasattr(ms, "register_tools")
