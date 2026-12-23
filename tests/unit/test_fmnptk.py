"""Unit tests for the FMNPTK source client (bawan/sources/twse/fmnptk.py).

Faithful port of TWSEMCPServer/sources/twse/fmnptk.py. Offline: the stub client replays the
canned reply from tests/fixtures/twse/fmnptk.json (built from the module docstring's example:
two 日期 columns named after the price before them; the all-time-high/low table is not read).
Spec: bawan.marketdata.fmnptk.
"""
import json
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.caching import year_cache_ttl
from bawan.sources.twse.fmnptk import FMNPTK_URL, YearlyTrading, _names, yearly_trading

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "twse"

FULL_FIELDS = ["年度", "成交股數", "成交金額", "成交筆數", "最高價", "日期", "最低價", "日期", "收盤平均價"]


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

def test_yearly_trading_parses_the_fixture():
    client = _StubClient(_fixture("fmnptk.json"))
    years = yearly_trading(client, "2330", "20261022")
    assert isinstance(years, list) and len(years) == 2
    assert years[0] == YearlyTrading(year=83, volume=260767893, value=43077714614,
                                     transactions=90627, high=Decimal("177.00"), high_date="10/05",
                                     low=Decimal("96.00"), low_date="9/05",
                                     average_close=Decimal("159.04"))
    # oldest first, one row per year; 年度 is a JSON number
    assert years[1].year == 84 and years[1].high_date == "12/05" and years[1].low_date == "1/05"
    # the reply's second table (近年最高/最低價) is not read


def test_duplicate_date_columns_are_named_after_their_price():
    assert _names(["年度", "最高價", "日期", "最低價", "日期"]) == \
        ["年度", "最高價", "最高價/日期", "最低價", "最低價/日期"]


def test_request_shape():
    client = _StubClient(_fixture("fmnptk.json"))
    yearly_trading(client, "2330", "20261022")
    call = client.calls[0]
    assert call["url"] == FMNPTK_URL
    assert call["params"] == {"response": "json", "date": "20261022", "stockNo": "2330"}
    assert call["cache_ttl"] == year_cache_ttl(2026)


# --- edge cases -------------------------------------------------------------------------

def test_unlisted_code_is_none():
    assert yearly_trading(_StubClient({"stat": "很抱歉，沒有符合條件的資料!"}), "9999", "20261022") is None


def test_yearly_table_missing_with_data_is_an_error():
    reply = {"stat": "OK", "tables": [{"fields": ["其他"], "data": [["x"]]}]}
    with pytest.raises(UpstreamFormatError, match="找不到年度成交表"):
        yearly_trading(_StubClient(reply), "2330", "20261022")


def test_yearly_table_missing_without_data_is_empty():
    assert yearly_trading(_StubClient({"stat": "OK", "tables": []}), "2330", "20261022") == []
    reply = {"stat": "OK", "tables": [{"fields": ["其他"], "data": []}]}
    assert yearly_trading(_StubClient(reply), "2330", "20261022") == []


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="FMNPTK"):
        yearly_trading(_StubClient("nope"), "2330", "20261022")


def test_ragged_row_is_an_error():
    reply = {"stat": "OK", "tables": [{"fields": FULL_FIELDS, "data": [[83]]}]}
    with pytest.raises(UpstreamFormatError, match="欄"):
        yearly_trading(_StubClient(reply), "2330", "20261022")


def test_non_numeric_year_is_an_error():
    reply = {"stat": "OK", "tables": [{"fields": FULL_FIELDS,
                                       "data": [["八十三", "1", "2", "3", "4", "5", "6", "7", "8"]]}]}
    with pytest.raises(UpstreamFormatError, match="年度格式已變更"):
        yearly_trading(_StubClient(reply), "2330", "20261022")
