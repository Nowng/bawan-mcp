"""Unit tests for the TPEx afterTrading/otc daily-quote source client (bawan/sources/tpex/daily_quotes.py).

Faithful port of TWSEMCPServer/sources/tpex/daily_quotes.py. Offline: a stub client replays the
canned reply from tests/fixtures/tpex/daily_quotes.json — no network.
"""
import json
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.tpex.daily_quotes import (
    DAILY_QUOTES_URL,
    OtcQuote,
    OtcQuoteDay,
    otc_daily_quotes,
)

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "tpex"


def _fixture(name: str) -> dict:
    return json.loads((_FIXTURES / name).read_text(encoding="utf-8"))


class _StubClient:
    def __init__(self, resp):
        self._resp = resp
        self.calls = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.calls.append({"url": url, "params": params, "cache_ttl": cache_ttl})
        return self._resp


def test_otc_daily_quotes_parses_the_fixture():
    day = otc_daily_quotes(_StubClient(_fixture("daily_quotes.json")))
    assert isinstance(day, OtcQuoteDay)
    assert day.date == "20250103"
    assert len(day.quotes) == 2
    first = day.quotes[0]
    assert isinstance(first, OtcQuote)
    assert first.code == "00679B"
    assert first.name == "元大美債20年"
    assert first.close == Decimal("28.63")
    assert first.change == "+0.23"
    assert first.volume == 24715000
    second = day.quotes[1]
    assert second.code == "3081"
    assert second.close is None  # "----" → None (no trades that day)
    assert second.change == "---"


def test_request_shape():
    client = _StubClient(_fixture("daily_quotes.json"))
    otc_daily_quotes(client)
    call = client.calls[0]
    assert call["url"] == DAILY_QUOTES_URL
    assert call["params"] == {"type": "EW", "response": "json"}
    assert call["cache_ttl"] == 600


def test_empty_reply_is_none():
    quiet = {"stat": "ok", "tables": [{"fields": [], "data": []}]}
    assert otc_daily_quotes(_StubClient(quiet)) is None


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="tables"):
        otc_daily_quotes(_StubClient(["not", "an", "object"]))
