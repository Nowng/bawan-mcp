"""Unit tests for the MOPS treasury-buybacks client (bawan/sources/mops/t35sc09.py: ajax_t35sc09
買回自己公司股份彙總 legacy page). Faithful port of TWSEMCPServer/sources/mops/t35sc09.py. Fully
offline: canned HTML from tests/fixtures/mops/ replayed through a stub client."""
import re
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.mops.legacy import UNEXPECTED_PAGE
from bawan.sources.mops.t35sc09 import treasury_buybacks

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "mops"


def _fixture(name: str) -> bytes:
    return (_FIXTURES / name).read_bytes()


class _StubClient:
    """Minimal stand-in for TWSEAPIClient recording calls and replaying canned replies."""

    def __init__(self, routes: Dict[str, Any] = None):
        self._routes = routes or {}
        self.bytes_calls: List[Dict[str, Any]] = []

    def fetch_bytes(self, url, data=None, params=None, headers=None, timeout=None,
                    method="GET", cache_ttl=0, session=None):
        self.bytes_calls.append({"url": url, "data": data, "params": params, "method": method,
                                 "cache_ttl": cache_ttl})
        reply = self._routes[url.rsplit("/", 1)[-1]]
        return reply(data) if callable(reply) else reply


# --- happy path --------------------------------------------------------------------

def test_finished_buyback_parsed():
    done, nothing, running = treasury_buybacks(
        _StubClient({"ajax_t35sc09": _fixture("ajax_t35sc09.html")}), "otc", "20100101", "20101231")
    assert done.code == "1785"
    assert done.name == "光洋科"
    assert done.resolution_date == "99/02/09"
    assert done.purpose == "1"
    assert done.amount_cap == Decimal("4519546749")
    assert done.planned_shares == 2500000
    assert done.price_low == Decimal("52.00")
    assert done.price_high == Decimal("120.00")
    assert done.period_start == "99/02/10"
    assert done.period_end == "99/04/09"
    assert done.completed == "Y"
    assert done.bought_shares == 661000
    assert done.cancelled_shares == 661000
    assert done.pct_of_planned == Decimal("26.44")
    assert done.bought_amount == Decimal("47206254")
    assert done.average_price == Decimal("71.42")
    assert done.pct_of_issued == Decimal("0.26")
    assert done.unfinished_reason == "為兼顧市場機制及全體股東利益，故本次買回庫藏股未能執行完畢。"


def test_nothing_bought_and_running_rows():
    _, nothing, running = treasury_buybacks(
        _StubClient({"ajax_t35sc09": _fixture("ajax_t35sc09.html")}), "otc", "20100101", "20101231")
    assert nothing.code == "5489"
    assert nothing.name == "彩富"
    assert nothing.completed == "Y"
    assert nothing.bought_shares == 0
    assert nothing.cancelled_shares is None  # empty cell
    assert nothing.unfinished_reason == "價格偏高"
    assert running.code == "5546"
    assert running.name == "永固-KY"
    assert running.completed == "N"
    assert running.bought_shares is None  # still executing: the numeric cells are empty
    assert running.average_price is None
    assert running.unfinished_reason == ""  # &nbsp; cell normalizes to ""
    assert running.period_start == "115/08/25"
    assert running.period_end == "115/10/23"


def test_title_date_and_totals_rows_are_skipped():
    buybacks = treasury_buybacks(
        _StubClient({"ajax_t35sc09": _fixture("ajax_t35sc09.html")}), "otc", "20100101", "20101231")
    assert [b.code for b in buybacks] == ["1785", "5489", "5546"]


# --- request shape ------------------------------------------------------------------

def test_form_fields_url_and_method():
    forms: List[Dict[str, Any]] = []

    def record(data):
        forms.append(dict(data))
        return _fixture("ajax_t35sc09.html")

    client = _StubClient({"ajax_t35sc09": record})
    treasury_buybacks(client, "sii", "20260901", "20260930")
    assert client.bytes_calls[0]["url"] == "https://mopsov.twse.com.tw/mops/web/ajax_t35sc09"
    assert client.bytes_calls[0]["method"] == "POST"
    assert client.bytes_calls[0]["cache_ttl"] == 600
    assert forms[0]["TYPEK"] == "sii"
    assert forms[0]["d1"] == "1150901"  # 西元 20260901 → ROC
    assert forms[0]["d2"] == "1150930"
    assert forms[0]["RD"] == "1"
    assert {"encodeURIComponent", "step", "firstin", "off"} <= set(forms[0])


# --- edge cases ----------------------------------------------------------------------

def test_no_data_returns_none():
    client = _StubClient({"ajax_t35sc09": _fixture("ajax_t35sc09_nodata.html")})
    assert treasury_buybacks(client, "sii", "20260901", "20260930") is None


def test_unexpected_page_raises():
    client = _StubClient({"ajax_t35sc09": "<html><body><p>系統維護中</p></body></html>".encode("utf-8")})
    with pytest.raises(UpstreamFormatError, match=re.escape(UNEXPECTED_PAGE)):
        treasury_buybacks(client, "otc", "20100101", "20101231")


def test_header_only_page_raises():
    html = "<table><tr><td>序號</td><td>公司代號</td><td>公司名稱</td></tr></table>".encode("utf-8")
    client = _StubClient({"ajax_t35sc09": html})
    with pytest.raises(UpstreamFormatError, match=re.escape(UNEXPECTED_PAGE)):
        treasury_buybacks(client, "otc", "20100101", "20101231")


def test_row_width_mismatch_raises_upstream_format_error():
    html = _fixture("ajax_t35sc09.html").decode("utf-8")
    html = html.replace("<td align='right'>     光洋科</td>", "", 1)  # one cell short
    client = _StubClient({"ajax_t35sc09": html.encode("utf-8")})
    with pytest.raises(UpstreamFormatError, match="資料列有 19 格，表頭有 20 欄"):
        treasury_buybacks(client, "otc", "20100101", "20101231")
