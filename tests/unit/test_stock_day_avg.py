"""Unit tests for the STOCK_DAY_AVG source client (bawan/sources/twse/stock_day_avg.py).

Faithful port of TWSEMCPServer/sources/twse/stock_day_avg.py. Offline: the stub client replays the
canned reply from tests/fixtures/twse/stock_day_avg.json (built from the module docstring's example).
Spec: bawan.marketdata.stock-day-avg.
"""
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.date_helper import taipei_today
from bawan.platform.errors import UpstreamFormatError
from bawan.sources.caching import month_cache_ttl
from bawan.sources.twse.stock_day_avg import (
    AVERAGE_LABEL,
    STOCK_DAY_AVG_URL,
    DailyClose,
    MonthlyCloses,
    monthly_closes,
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

def test_monthly_closes_parses_the_fixture():
    client = _StubClient(_fixture("stock_day_avg.json"))
    report = monthly_closes(client, "2330", "20250103")
    assert isinstance(report, MonthlyCloses)
    assert report.date == "20250103"
    assert report.title == "114年01月 2330 台積電 日收盤價及月平均收盤價"
    assert report.closes == [
        DailyClose(day=date(2025, 1, 2), close=Decimal("1065.00")),
        DailyClose(day=date(2025, 1, 22), close=Decimal("1135.00")),
    ]
    # the 月平均收盤價 row becomes .average, printed without thousands separators
    assert report.average == Decimal("1102.00")


def test_request_shape_with_and_without_date():
    client = _StubClient(_fixture("stock_day_avg.json"))
    monthly_closes(client, "2330", "20250103")
    assert client.calls[0]["url"] == STOCK_DAY_AVG_URL
    assert client.calls[0]["params"] == {"response": "json", "stockNo": "2330", "date": "20250103"}
    assert client.calls[0]["cache_ttl"] == month_cache_ttl(2025, 1)
    monthly_closes(client, "2330")
    assert client.calls[1]["params"] == {"response": "json", "stockNo": "2330"}
    assert client.calls[1]["cache_ttl"] == month_cache_ttl(taipei_today().year, taipei_today().month)


# --- edge cases -------------------------------------------------------------------------

def test_unlisted_code_is_none():
    assert monthly_closes(_StubClient({"stat": "很抱歉，沒有符合條件的資料!"}), "9999") is None


def test_ok_without_data_is_an_empty_month():
    report = monthly_closes(_StubClient({"stat": "OK", "date": "20250103", "title": "t"}), "2330", "20250103")
    assert (report.closes, report.average) == ([], None)


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="STOCK_DAY_AVG"):
        monthly_closes(_StubClient("nope"), "2330", "20250103")


def test_ragged_row_is_an_error():
    reply = {"stat": "OK", "fields": ["日期", "收盤價"], "data": [["114/01/02"]]}
    with pytest.raises(UpstreamFormatError, match="欄"):
        monthly_closes(_StubClient(reply), "2330", "20250103")


def test_unknown_label_in_the_day_column_is_an_error():
    reply = {"stat": "OK", "fields": ["日期", "收盤價"], "data": [["年平均值", "1102.00"]]}
    with pytest.raises(UpstreamFormatError, match="不認得的值"):
        monthly_closes(_StubClient(reply), "2330", "20250103")


def test_missing_close_is_none():
    reply = {"stat": "OK", "fields": ["日期", "收盤價"],
             "data": [["114/01/02", "--"], [AVERAGE_LABEL, "--"]]}
    report = monthly_closes(_StubClient(reply), "2330", "20250103")
    assert report.closes[0].close is None
    assert report.average is None
