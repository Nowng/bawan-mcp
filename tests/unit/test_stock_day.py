"""Unit tests for the STOCK_DAY source client (bawan/sources/twse/stock_day.py).

Faithful port of TWSEMCPServer/sources/twse/stock_day.py. Offline: the stub client replays the
canned reply from tests/fixtures/twse/stock_day.json (built from the module docstring's example,
plus a "--" day with no trade). Spec: bawan.marketdata.stock-day.
"""
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.caching import month_cache_ttl
from bawan.sources.twse.stock_day import (
    STOCK_DAY_URL,
    StockDayMonth,
    StockDayRow,
    stock_day_month,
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

def test_stock_day_month_parses_the_fixture():
    client = _StubClient(_fixture("stock_day.json"))
    report = stock_day_month(client, "2330", 2026, 9)
    assert isinstance(report, StockDayMonth)
    assert report.code == "2330"
    assert report.name == "台積電"
    assert report.title == "115年09月 2330 台積電           各日成交資訊"
    traded, untraded = report.rows
    assert traded == StockDayRow(
        day=date(2026, 9, 1), volume=31855287, value=77463413685,
        open=Decimal("2395.00"), high=Decimal("2440.00"), low=Decimal("2390.00"),
        close=Decimal("2440.00"), change="+35.00", transactions=65271)
    # a day without a trade: prices/volume/transactions are None, change kept as published
    assert untraded.day == date(2026, 9, 2)
    assert (untraded.volume, untraded.value, untraded.transactions) == (None, None, None)
    assert (untraded.open, untraded.high, untraded.low, untraded.close) == (None, None, None, None)
    assert untraded.change == " 0.00"


def test_request_shape():
    client = _StubClient(_fixture("stock_day.json"))
    stock_day_month(client, "2330", 2026, 9)
    call = client.calls[0]
    assert call["url"] == STOCK_DAY_URL
    assert call["params"] == {"response": "json", "stockNo": "2330", "date": "20260901"}
    assert call["cache_ttl"] == month_cache_ttl(2026, 9)


# --- edge cases -------------------------------------------------------------------------

def test_unlisted_code_or_quiet_month_is_none():
    client = _StubClient({"stat": "很抱歉，沒有符合條件的資料!"})
    assert stock_day_month(client, "9999", 2026, 9) is None


def test_empty_data_is_none():
    assert stock_day_month(_StubClient({"stat": "OK", "data": []}), "2330", 2026, 9) is None


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="STOCK_DAY"):
        stock_day_month(_StubClient(["not", "an", "object"]), "2330", 2026, 9)


def test_changed_date_column_is_an_error():
    reply = _fixture("stock_day.json")
    reply["data"][0][0] = "2026-09-01"  # not the ROC "115/09/01" form
    with pytest.raises(UpstreamFormatError, match="日期格式已變更"):
        stock_day_month(_StubClient(reply), "2330", 2026, 9)


def test_title_without_the_code_names_nothing():
    reply = _fixture("stock_day.json")
    reply["title"] = "115年09月 9999 某公司           各日成交資訊"
    assert stock_day_month(_StubClient(reply), "2330", 2026, 9).name == ""
