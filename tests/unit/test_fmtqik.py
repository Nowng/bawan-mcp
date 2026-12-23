"""Unit tests for the FMTQIK source client (bawan/sources/twse/fmtqik.py).

Faithful port of TWSEMCPServer/sources/twse/fmtqik.py. Offline: the stub client replays the
canned reply from tests/fixtures/twse/fmtqik.json (built from the module docstring's example:
market-wide daily turnover + TAIEX close, 漲跌點數 signed as published).
Spec: bawan.marketdata.fmtqik.
"""
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.date_helper import taipei_today
from bawan.platform.errors import UpstreamFormatError
from bawan.sources.caching import month_cache_ttl
from bawan.sources.twse.fmtqik import FMTQIK_URL, MarketDay, MarketMonth, market_turnover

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

def test_market_turnover_parses_the_fixture():
    client = _StubClient(_fixture("fmtqik.json"))
    report = market_turnover(client, "20250103")
    assert isinstance(report, MarketMonth)
    assert report == MarketMonth(date="20250103", title="114年01月市場成交資訊", days=[
        MarketDay(day=date(2025, 1, 2), volume=6901476303, value=379129283886,
                  transactions=2742811, index=Decimal("22832.06"), change=Decimal("-203.04")),
        MarketDay(day=date(2025, 1, 3), volume=8123456789, value=412345678901,
                  transactions=2987654, index=Decimal("23105.22"), change=Decimal("273.16")),
    ])
    # 漲跌點數 keeps its published sign
    assert report.days[0].change < 0 and report.days[1].change > 0


def test_request_shape_with_and_without_date():
    client = _StubClient(_fixture("fmtqik.json"))
    market_turnover(client, "20250103")
    call = client.calls[0]
    assert call["url"] == FMTQIK_URL
    assert call["params"] == {"response": "json", "date": "20250103"}  # market-wide: no stockNo
    assert call["cache_ttl"] == month_cache_ttl(2025, 1)
    market_turnover(client)
    assert client.calls[1]["params"] == {"response": "json"}
    assert client.calls[1]["cache_ttl"] == month_cache_ttl(taipei_today().year, taipei_today().month)


# --- edge cases -------------------------------------------------------------------------

def test_non_ok_reply_is_none():
    assert market_turnover(_StubClient({"stat": "很抱歉，沒有符合條件的資料!"}), "20250103") is None


def test_ok_without_data_is_an_empty_month():
    report = market_turnover(_StubClient({"stat": "OK", "date": "20250103", "title": "t"}), "20250103")
    assert (report.date, report.title, report.days) == ("20250103", "t", [])


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="FMTQIK"):
        market_turnover(_StubClient([1, 2]), "20250103")


def test_ragged_row_is_an_error():
    reply = {"stat": "OK", "fields": ["日期", "成交股數", "成交金額", "成交筆數",
                                      "發行量加權股價指數", "漲跌點數"],
             "data": [["114/01/02", "1"]]}
    with pytest.raises(UpstreamFormatError, match="欄"):
        market_turnover(_StubClient(reply), "20250103")


def test_changed_date_column_is_an_error():
    reply = _fixture("fmtqik.json")
    reply["data"][0][0] = "2025-01-02"  # not the ROC "114/01/02" form
    with pytest.raises(UpstreamFormatError, match="日期格式已變更"):
        market_turnover(_StubClient(reply), "20250103")
