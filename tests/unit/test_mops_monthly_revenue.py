"""Unit tests for the MOPS monthly-revenue client (bawan/sources/mops/monthly_revenue.py:
t05st10_ifrs 每月自結營收). Faithful port of TWSEMCPServer/sources/mops/monthly_revenue.py. Fully
offline: canned MOPS JSON replies from tests/fixtures/mops/ replayed through a stub client."""
import json
from pathlib import Path
from typing import Any, Dict, List

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.mops.monthly_revenue import monthly_revenue

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "mops"


def _fixture(name: str) -> Dict[str, Any]:
    return json.loads((_FIXTURES / name).read_bytes().decode("utf-8"))


class _StubClient:
    """Minimal stand-in for TWSEAPIClient recording calls and replaying canned replies."""

    def __init__(self, routes: Dict[str, Any] = None):
        self._routes = routes or {}
        self.json_calls: List[Dict[str, Any]] = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.json_calls.append({"url": url, "json_body": json_body, "cache_ttl": cache_ttl})
        reply = self._routes[url.rsplit("/", 1)[-1]]
        return reply(json_body) if callable(reply) else reply


# --- happy path --------------------------------------------------------------------

def test_latest_revenue_parsed():
    client = _StubClient({"t05st10_ifrs": _fixture("t05st10_ifrs.json")})
    report = monthly_revenue(client, "2330")
    assert client.json_calls[0]["url"] == "https://mops.twse.com.tw/mops/api/t05st10_ifrs"
    assert client.json_calls[0]["json_body"] == {"companyId": "2330", "dataType": "1", "year": "",
                                                 "month": "", "subsidiaryCompanyId": ""}
    assert report.name == "台積電"
    assert report.period == (2026, 9)  # yymm 11509
    assert report.current == 511857399  # the 本月 row, commas stripped
    assert [(item.label, item.value) for item in report.items] == [
        ("本月", "511,857,399"),
        ("去年同期", "330,980,920"),
        ("增減金額", "180,876,479"),
        ("增減百分比", "54.65"),
        ("本年累計", "3,898,726,974"),
        ("去年累計", "2,762,963,851"),
        ("增減金額", "1,135,763,123"),
        ("增減百分比", "41.11"),
        ("備註/營收變化原因說明", "因先進製程產品需求增加所致。"),
    ]


def test_specific_month_body():
    client = _StubClient({"t05st10_ifrs": _fixture("t05st10_ifrs.json")})
    monthly_revenue(client, "2330", 2026, 8)
    assert client.json_calls[0]["json_body"] == {"companyId": "2330", "dataType": "2", "year": "115",
                                                 "month": "8", "subsidiaryCompanyId": ""}


def test_pre_ifrs_period_without_data():
    report = monthly_revenue(_StubClient({"t05st10_ifrs": _fixture("t05st10_ifrs_pre_ifrs.json")}),
                             "2330", 2009, 12)
    assert report.period == (2009, 12)  # yymm 09812, no data rows at all
    assert report.items == []
    assert report.current is None


# --- edge cases --------------------------------------------------------------------

def test_no_matching_data_returns_none():
    reply = {"code": 406, "message": "查無相符資料", "result": None}
    assert monthly_revenue(_StubClient({"t05st10_ifrs": reply}), "2330") is None


def test_row_width_mismatch_raises_upstream_format_error():
    reply = {"code": 200, "message": "查詢成功", "result": {
        "companyAbbreviation": "測試", "yymm": "11509",
        "titles": [{"main": "項目"}, {"main": "營業收入淨額"}],
        "data": [["本月", "1", "2"]]}}
    with pytest.raises(UpstreamFormatError, match="資料列與 titles 對不上"):
        monthly_revenue(_StubClient({"t05st10_ifrs": reply}), "2330", 2026, 9)


def test_changed_titles_raise_upstream_format_error():
    reply = {"code": 200, "message": "查詢成功", "result": {
        "companyAbbreviation": "測試", "yymm": "11509",
        "titles": [{"main": "月份"}],
        "data": [["1月", "2"]]}}
    with pytest.raises(UpstreamFormatError, match="欄位已變更"):
        monthly_revenue(_StubClient({"t05st10_ifrs": reply}), "2330", 2026, 9)
