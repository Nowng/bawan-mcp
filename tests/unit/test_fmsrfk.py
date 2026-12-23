"""Unit tests for the FMSRFK source client (bawan/sources/twse/fmsrfk.py).

Faithful port of TWSEMCPServer/sources/twse/fmsrfk.py. Offline: the stub client replays the
canned reply from tests/fixtures/twse/fmsrfk.json (built from the module docstring's example:
年度/月份 are JSON numbers, the rest strings with thousands separators).
Spec: bawan.marketdata.fmsrfk.
"""
import json
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.date_helper import taipei_today
from bawan.platform.errors import UpstreamFormatError
from bawan.sources.caching import year_cache_ttl
from bawan.sources.twse.fmsrfk import (
    FMSRFK_URL,
    MonthlyTrading,
    MonthlyTradingYear,
    monthly_trading,
)

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "twse"

FULL_FIELDS = ["年度", "月份", "最高價", "最低價", "加權(A/B)平均價", "成交筆數", "成交金額(A)", "成交股數(B)", "週轉率(%)"]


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

def test_monthly_trading_parses_the_fixture():
    client = _StubClient(_fixture("fmsrfk.json"))
    report = monthly_trading(client, "2330", "20250103")
    assert isinstance(report, MonthlyTradingYear)
    assert report.title == "114年2330 台積電           月成交資訊"
    assert report.months == [
        MonthlyTrading(year=114, month=1, high=Decimal("1160.00"), low=Decimal("1055.00"),
                       average=Decimal("1105.45"), transactions=919543, value=726797248009,
                       volume=657463196, turnover=Decimal("2.53")),
        MonthlyTrading(year=114, month=2, high=Decimal("1230.00"), low=Decimal("1140.00"),
                       average=Decimal("1180.20"), transactions=812345, value=718900123456,
                       volume=609123456, turnover=Decimal("2.14")),
    ]


def test_request_shape_with_and_without_date():
    client = _StubClient(_fixture("fmsrfk.json"))
    monthly_trading(client, "2330", "20250103")
    call = client.calls[0]
    assert call["url"] == FMSRFK_URL
    assert call["params"] == {"response": "json", "stockNo": "2330", "date": "20250103"}
    assert call["cache_ttl"] == year_cache_ttl(2025)
    monthly_trading(client, "2330")
    assert client.calls[1]["params"] == {"response": "json", "stockNo": "2330"}
    assert client.calls[1]["cache_ttl"] == year_cache_ttl(taipei_today().year)


# --- edge cases -------------------------------------------------------------------------

def test_unlisted_code_is_none():
    assert monthly_trading(_StubClient({"stat": "很抱歉，沒有符合條件的資料!"}), "9999") is None


def test_ok_without_data_is_an_empty_year():
    report = monthly_trading(_StubClient({"stat": "OK", "title": "t"}), "2330", "20250103")
    assert (report.title, report.months) == ("t", [])


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="FMSRFK"):
        monthly_trading(_StubClient("nope"), "2330", "20250103")


def test_ragged_row_is_an_error():
    reply = {"stat": "OK", "fields": FULL_FIELDS, "data": [[114, 1]]}
    with pytest.raises(UpstreamFormatError, match="欄"):
        monthly_trading(_StubClient(reply), "2330", "20250103")


def test_non_numeric_year_or_month_is_an_error():
    reply = {"stat": "OK", "fields": FULL_FIELDS,
             "data": [["一百十四", 1, "1", "2", "3", "4", "5", "6", "7"]]}
    with pytest.raises(UpstreamFormatError, match="年度／月份格式已變更"):
        monthly_trading(_StubClient(reply), "2330", "20250103")
