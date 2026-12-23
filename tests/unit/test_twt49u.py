"""Unit tests for the TWT49U source client (bawan/sources/twse/twt49u.py).

Faithful port of TWSEMCPServer/sources/twse/twt49u.py. Offline: the stub client replays the
canned reply from tests/fixtures/twse/twt49u.json (built from the module docstring's example:
stock + ETF rows, "115年06月11日" dates, "" and "N/A" where nothing was filed).
Spec: bawan.marketdata.twt49u.
"""
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.caching import day_cache_ttl
from bawan.sources.twse.twt49u import (
    TWT49U_URL,
    ExRightReport,
    ExRightResult,
    exright_results,
)

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "twse"


def _fixture(name: str) -> dict:
    return json.loads((_FIXTURES / name).read_text(encoding="utf-8"))


class _StubClient:
    """Minimal stand-in for TWSEAPIClient recording calls and replaying canned replies."""

    def __init__(self, resp):
        self._resp = resp
        self.calls = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.calls.append({"url": url, "params": params, "cache_ttl": cache_ttl})
        return self._resp


# --- happy path ------------------------------------------------------------------------

def test_exright_results_parses_the_fixture():
    client = _StubClient(_fixture("twt49u.json"))
    report = exright_results(client, date(2026, 1, 1), date(2026, 9, 30))
    assert isinstance(report, ExRightReport)
    assert report.found and report.stat == "OK"
    tsmc, etf = report.results
    assert tsmc == ExRightResult(
        day=date(2026, 6, 11), code="2330", name="台積電",
        close_before=Decimal("2255.00"), reference=Decimal("2248.99"),
        rights_and_dividend=Decimal("6.000035"), kind="息",
        limit_up=Decimal("2470.00"), limit_down=Decimal("2025.00"),
        opening_reference=Decimal("2250.00"), ex_dividend_reference=Decimal("2248.99"),
        nav_per_share="248.05", eps="49.33")
    # the ETF row keeps the last two columns as published ("58.69" / "N/A")
    assert etf.day == date(2026, 1, 22) and etf.code == "0056" and etf.name == "元大高股息"
    assert (etf.nav_per_share, etf.eps) == ("58.69", "N/A")


def test_request_shape():
    client = _StubClient(_fixture("twt49u.json"))
    exright_results(client, date(2026, 1, 1), date(2026, 9, 30))
    call = client.calls[0]
    assert call["url"] == TWT49U_URL
    assert call["params"] == {"startDate": "20260101", "endDate": "20260930", "response": "json"}
    assert call["cache_ttl"] == day_cache_ttl("20260930")


# --- edge cases -------------------------------------------------------------------------

def test_nothing_to_report_keeps_twse_reason():
    reply = {"stat": "很抱歉，沒有符合條件的資料!", "fields": [], "data": []}
    report = exright_results(_StubClient(reply), date(2026, 1, 1), date(2026, 9, 30))
    assert (report.found, report.stat, report.results) == (
        False, "很抱歉，沒有符合條件的資料!", [])


def test_bad_date_window_keeps_twse_reason():
    reply = {"stat": "開始日期大於結束日期，請重新查詢!"}
    report = exright_results(_StubClient(reply), date(2026, 9, 30), date(2026, 1, 1))
    assert (report.found, report.stat, report.results) == (False, "開始日期大於結束日期，請重新查詢!", [])


def test_ok_without_data_is_an_empty_report():
    report = exright_results(_StubClient({"stat": "OK"}), date(2026, 1, 1), date(2026, 9, 30))
    assert (report.found, report.results) == (True, [])


def test_missing_stat_says_no_response():
    report = exright_results(_StubClient({"fields": [], "data": []}), date(2026, 1, 1), date(2026, 9, 30))
    assert (report.found, report.stat, report.results) == (False, "無回應", [])


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="TWT49U"):
        exright_results(_StubClient("nope"), date(2026, 1, 1), date(2026, 9, 30))


def test_changed_date_column_is_an_error():
    reply = _fixture("twt49u.json")
    reply["data"][0][0] = "2026-06-11"  # not the "115年06月11日" form
    with pytest.raises(UpstreamFormatError, match="資料日期格式已變更"):
        exright_results(_StubClient(reply), date(2026, 1, 1), date(2026, 9, 30))
