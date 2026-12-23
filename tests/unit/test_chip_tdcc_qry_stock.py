"""Unit tests for the TDCC 集保查詢頁 qryStock source (bawan/sources/tdcc/qry_stock.py).

Faithful port of TWSEMCPServer/sources/tdcc/qry_stock.py. Offline: HTML fixtures (form page with
SYNCHRONIZER_TOKEN + firDate + newest-first week select; result-table variants incl. 差異數調整,
合… → TOTAL, 查無此資料) replayed by a stub client that records the GET/POST sequence — no network.
"""
from decimal import Decimal

import pytest
import requests

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.tdcc.levels import TOTAL, LevelHolding
from bawan.sources.tdcc.qry_stock import (
    FIELDS,
    HEADERS,
    NO_DATA_TEXT,
    SOURCE,
    URL,
    StockQuery,
    WeekDistribution,
    _levels,
)

_HEADER_ROW = ("<tr><th>序</th><th>持股/單位數分級</th><th>人數</th><th>股數/單位數</th>"
               "<th>占集保庫存數比例 (%)</th></tr>")
# The 差異數調整 row keeps its sign and has an empty 人數 cell; 合　計 uses U+3000 (written below).
_RESULT_TABLE = (
    "<table>" + _HEADER_ROW +
    "<tr><td>1</td><td>1-999</td><td>2,459,344</td><td>287,438,824</td><td>1.10</td></tr>"
    "<tr><td>2</td><td>1,000-1,500</td><td>1,234,567</td><td>1,500,000,000</td><td>5.78</td></tr>"
    "<tr><td>15</td><td>1,000,001以上</td><td>1,482</td><td>21,987,181,886</td><td>84.78</td></tr>"
    "<tr><td>16</td><td>差異數調整（說明4）</td><td></td><td><font color=\"red\">-6,000</font></td><td>-0.00</td></tr>"
    "<tr><td>17</td><td>合\u3000計</td><td>3,007,088</td><td>25,932,370,067</td><td>100.00</td></tr>"
    "</table>"
)
_FORM_PAGE = (
    '<html><body><form method="post" action="/portal/zh/smWeb/qryStock">'
    '<input type="hidden" name="SYNCHRONIZER_TOKEN" value="tok-1">'
    '<input type="hidden" name="firDate" value="20261008">'
    '<select name="scaDate">'
    '<option value="20261008">2026-10-08</option>'
    '<option value="20261001">2026-10-01</option>'
    '<option value="20260924">2026-09-24</option>'
    '</select>'
    '<input type="submit" name="method" value="submit">'
    '</form></body></html>'
)
_FORM_PAGE_2 = _FORM_PAGE.replace("tok-1", "tok-9")
_RESULT_PAGE = '<input type="hidden" name="SYNCHRONIZER_TOKEN" value="tok-2">' + _RESULT_TABLE
_RESULT_PAGE_2 = '<input type="hidden" name="SYNCHRONIZER_TOKEN" value="tok-3">' + _RESULT_TABLE
# Every real reply carries the next token; the 查無此資料 page is the same table, single-cell row.
_NO_DATA_PAGE = ('<input type="hidden" name="SYNCHRONIZER_TOKEN" value="tok-2">'
                 "<table>" + _HEADER_ROW + "<tr><td>查無此資料</td></tr></table>")
# An error page: token present (so the POST harvest succeeds) but neither table nor notice.
_GARBAGE_PAGE = '<input type="hidden" name="SYNCHRONIZER_TOKEN" value="tok-3"><html><body>系統維護中</body></html>'
_FORM_NO_TOKEN = (
    '<html><form><input name="firDate" value="20261008">'
    '<select name="scaDate"><option value="20261008">2026-10-08</option></select></form></html>'
)


class _StubClient:
    """Replays the given bodies in order (last repeats) and records every fetch_bytes call."""

    def __init__(self, *responses: bytes):
        self._responses = list(responses)
        self.calls = []

    def fetch_bytes(self, url, **kwargs):
        self.calls.append({"url": url, **kwargs})
        return self._responses[min(len(self.calls) - 1, len(self._responses) - 1)]


def test_constants():
    assert URL == "https://www.tdcc.com.tw/portal/zh/smWeb/qryStock"
    assert SOURCE == "集保查詢頁"
    assert NO_DATA_TEXT == "查無此資料"
    assert FIELDS == ("序", "持股/單位數分級", "人數", "股數/單位數", "占集保庫存數比例 (%)")
    assert HEADERS == {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def test_load_reads_token_first_date_and_weeks_newest_first():
    q = StockQuery(_StubClient(_FORM_PAGE.encode("utf-8")))
    assert q._token == "tok-1"
    assert q.first_date == "20261008"
    assert q.dates == ["20261008", "20261001", "20260924"]


def test_load_without_token_raises():
    with pytest.raises(UpstreamFormatError, match="找不到 token 或日期清單"):
        StockQuery(_StubClient(_FORM_NO_TOKEN.encode("utf-8")))


def test_week_parses_table_skips_adjustment_and_maps_total():
    q = StockQuery(_StubClient(_FORM_PAGE.encode("utf-8"), _RESULT_PAGE.encode("utf-8")))
    wd = q.week("2330", "20261008")
    assert wd.levels == [
        LevelHolding(1, 2459344, 287438824, Decimal("1.10")),
        LevelHolding(2, 1234567, 1500000000, Decimal("5.78")),
        LevelHolding(15, 1482, 21987181886, Decimal("84.78")),
        LevelHolding(TOTAL, 3007088, 25932370067, Decimal("100.00")),  # 合　計, even though 序 says 17
    ]
    assert not any(h.level == 16 for h in wd.levels)  # 差異數調整 skipped, sign and all
    assert wd.total == LevelHolding(TOTAL, 3007088, 25932370067, Decimal("100.00"))
    assert q._token == "tok-2"  # harvested from the reply


def test_week_post_shape():
    client = _StubClient(_FORM_PAGE.encode("utf-8"), _RESULT_PAGE.encode("utf-8"))
    q = StockQuery(client)
    q.week("2330", "20261008")
    get_call, post_call = client.calls
    assert get_call["url"] == URL
    assert get_call["headers"] == HEADERS
    assert get_call["timeout"] == 60
    assert isinstance(get_call["session"], requests.Session)
    assert "method" not in get_call  # a plain GET
    assert post_call["url"] == URL
    assert post_call["method"] == "POST"
    assert post_call["headers"] == HEADERS
    assert post_call["timeout"] == 60
    assert post_call["session"] is get_call["session"]  # the query's own session, reused
    assert post_call["data"] == {
        "SYNCHRONIZER_TOKEN": "tok-1",
        "SYNCHRONIZER_URI": "/portal/zh/smWeb/qryStock",
        "method": "submit",
        "firDate": "20261008",
        "scaDate": "20261008",
        "sqlMethod": "StockNo",
        "stockNo": "2330",
        "stockName": "",
    }


def test_each_post_uses_the_token_the_previous_reply_issued():
    client = _StubClient(_FORM_PAGE.encode("utf-8"), _RESULT_PAGE.encode("utf-8"),
                         _RESULT_PAGE_2.encode("utf-8"))
    q = StockQuery(client)
    q.week("2330", "20261008")
    q.week("2330", "20261001")
    assert [c.get("method", "GET") for c in client.calls] == ["GET", "POST", "POST"]
    assert client.calls[1]["data"]["SYNCHRONIZER_TOKEN"] == "tok-1"
    assert client.calls[2]["data"]["SYNCHRONIZER_TOKEN"] == "tok-2"
    assert client.calls[2]["data"]["scaDate"] == "20261001"


def test_reply_without_token_reloads_the_page():
    client = _StubClient(_FORM_PAGE.encode("utf-8"), _RESULT_TABLE.encode("utf-8"),
                         _FORM_PAGE_2.encode("utf-8"), _RESULT_PAGE_2.encode("utf-8"))
    q = StockQuery(client)
    wd = q.week("2330", "20261008")
    assert [c.get("method", "GET") for c in client.calls] == ["GET", "POST", "GET"]
    assert client.calls[2]["url"] == URL
    assert q._token == "tok-9"  # fresh token from the reloaded page
    assert wd.levels[-1].level == TOTAL
    q.week("2330", "20261001")
    assert client.calls[3]["data"]["SYNCHRONIZER_TOKEN"] == "tok-9"


def test_no_data_reply_is_none():
    q = StockQuery(_StubClient(_FORM_PAGE.encode("utf-8"), _NO_DATA_PAGE.encode("utf-8")))
    assert q.week("9999", "20261008") is None


def test_unparseable_reply_raises():
    q = StockQuery(_StubClient(_FORM_PAGE.encode("utf-8"), _GARBAGE_PAGE.encode("utf-8")))
    with pytest.raises(UpstreamFormatError, match="集保查詢頁 20261008 週的回應無法解析"):
        q.week("2330", "20261008")


def test_week_distribution_is_frozen():
    wd = WeekDistribution([LevelHolding(TOTAL, 7, 8, Decimal("100.00"))])
    with pytest.raises(Exception, match="cannot assign"):
        wd.levels = []


def test_levels_strips_inline_tags():
    html = ("<table>" + _HEADER_ROW +
            "<tr><td>1</td><td><a href=\"#\">1-999</a></td><td><b>2,459,344</b></td>"
            "<td>287,438,824</td><td>1.10</td></tr>"
            "<tr><td>17</td><td>合\u3000計</td><td>3,007,088</td><td>25,932,370,067</td>"
            "<td>100.00</td></tr></table>")
    assert _levels(html) == [
        LevelHolding(1, 2459344, 287438824, Decimal("1.10")),
        LevelHolding(TOTAL, 3007088, 25932370067, Decimal("100.00")),
    ]


def test_levels_finds_the_table_by_its_header_among_others():
    html = "<table><tr><td>導覽列</td></tr></table>" + _RESULT_TABLE
    assert [h.level for h in _levels(html)] == [1, 2, 15, TOTAL]


def test_levels_without_the_result_table_is_empty():
    assert _levels("<html><body>系統維護中</body></html>") == []


def test_levels_bad_numbers_raise():
    html = ("<table>" + _HEADER_ROW +
            "<tr><td>1</td><td>1-999</td><td>--</td><td>287,438,824</td><td>1.10</td></tr>"
            "<tr><td>17</td><td>合\u3000計</td><td>3,007,088</td><td>25,932,370,067</td>"
            "<td>100.00</td></tr></table>")
    with pytest.raises(UpstreamFormatError, match="結果表的數字格式已變更"):
        _levels(html)
