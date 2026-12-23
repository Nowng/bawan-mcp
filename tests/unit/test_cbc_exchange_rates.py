"""Unit tests for the CBC (中央銀行) exchange-rates source client (bawan/sources/cbc/exchange_rates.py).

Faithful port of TWSEMCPServer/sources/cbc/exchange_rates.py. Offline: the BP01D01 reply is canned in
tests/fixtures/cbc/ (shape and sample rows from the reference module's docstring); network calls use a
stub client.
"""
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.cbc.exchange_rates import CACHE_TTL, FILE, URL, exchange_rates

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "cbc"


def _fixture() -> dict:
    return json.loads((_FIXTURES / "bp01d01.json").read_text(encoding="utf-8"))


def _reply_with_rows(rows) -> dict:
    reply = _fixture()
    reply["data"]["dataSets"] = [list(r) for r in rows]
    return reply


class _StubClient:
    """Minimal stand-in for TWSEAPIClient recording calls and replaying canned replies."""

    def __init__(self, reply):
        self._reply = reply
        self.json_calls = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.json_calls.append({"url": url, "params": params, "timeout": timeout, "cache_ttl": cache_ttl})
        return self._reply


def test_exchange_rates_parses_currencies_days_and_missing_quotes():
    table = exchange_rates(_StubClient(_fixture()))
    # Stray spaces in Table1 names are stripped; the direction is as published (NT$ per US$, US$ per euro).
    assert table.currencies == ("新台幣NTD/USD", "日圓JPY/USD", "菲律賓披索PHP/USD", "歐元USD/EUR", "馬克DEM/USD")
    assert table.last_updated == "2026-10-01"
    first, last = table.days
    assert first.date == date(1993, 1, 5)
    # Decimal keeps the published digits; "-" (歐元/馬克 in 1993) becomes None.
    assert first.rates == (Decimal("25.405"), Decimal("125.25"), None, None, Decimal("1.6255"))
    assert last.date == date(2026, 9, 30)
    assert last.rates == (Decimal("31.852"), Decimal("156.89"), Decimal("62.649"), Decimal("1.1347"), None)


def test_exchange_rates_requests_bp01d01_with_cache_ttl():
    client = _StubClient(_fixture())
    exchange_rates(client)
    call = client.json_calls[0]
    assert call["url"] == URL
    assert call["params"] == {"FileName": FILE}
    assert call["timeout"] == 60
    assert call["cache_ttl"] == CACHE_TTL


def test_exchange_rates_returns_none_without_days_or_currencies():
    reply = _fixture()
    reply["data"]["dataSets"] = []
    assert exchange_rates(_StubClient(reply)) is None
    reply = _fixture()
    reply["data"]["structure"]["Table1"] = []
    assert exchange_rates(_StubClient(reply)) is None


def test_exchange_rates_last_updated_empty_without_meta():
    reply = _fixture()
    del reply["meta"]
    assert exchange_rates(_StubClient(reply)).last_updated == ""


def test_exchange_rates_shape_changes_raise():
    # data.structure.Table1 / data.dataSets missing (or the reply is not a JSON object).
    with pytest.raises(UpstreamFormatError, match="結構已變更"):
        exchange_rates(_StubClient({"meta": {}, "data": {"rows": []}}))
    with pytest.raises(UpstreamFormatError, match="結構已變更"):
        exchange_rates(_StubClient(["not", "a", "dict"]))
    # A row does not match Table1's currency count.
    with pytest.raises(UpstreamFormatError, match="對不上"):
        exchange_rates(_StubClient(_reply_with_rows([["20260930", "31.852"]])))
    # The date is no longer YYYYMMDD.
    with pytest.raises(UpstreamFormatError, match="日期格式"):
        exchange_rates(_StubClient(_reply_with_rows([["2026-09-30", "31.852", "156.89", "62.649", "1.1347", "-"]])))
    # A rate cell is neither "-" nor a number.
    with pytest.raises(UpstreamFormatError, match="匯率格式"):
        exchange_rates(_StubClient(_reply_with_rows([["19930105", "N/A", "125.25", "-", "-", "1.6255"]])))
