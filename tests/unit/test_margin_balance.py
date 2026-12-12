"""Unit tests for the TPEx margin/balance source client (bawan/sources/tpex/margin_balance.py).

Faithful port of TWSEMCPServer/sources/tpex/margin_balance.py. Offline: a stub client replays the
canned reply from tests/fixtures/tpex/margin_balance.json — no network.
"""
import json
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.tpex.margin_balance import (
    MARGIN_BALANCE_URL,
    OtcCreditSide,
    OtcMarginDay,
    otc_margin_balances,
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


def test_otc_margin_balances_parses_the_fixture():
    day = otc_margin_balances(_StubClient(_fixture("margin_balance.json")))
    assert isinstance(day, OtcMarginDay)
    assert day.date == "20250103"
    assert len(day.balances) == 2
    first = day.balances[0]
    assert first.code == "00679B"
    assert first.name == "元大美債20年"
    assert isinstance(first.margin, OtcCreditSide)
    assert first.margin.balance == 27896
    assert len(day.totals) == 2
    assert day.totals[0].label == "合計(張)"


def test_request_shape():
    client = _StubClient(_fixture("margin_balance.json"))
    otc_margin_balances(client)
    call = client.calls[0]
    assert call["url"] == MARGIN_BALANCE_URL
    assert call["params"] == {"response": "json"}


def test_empty_reply_is_an_empty_day():
    empty = {"stat": "ok", "tables": [{"fields": [], "data": []}]}
    day = otc_margin_balances(_StubClient(empty))
    assert day.date == ""
    assert day.balances == []
    assert day.totals == []


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="balance"):
        otc_margin_balances(_StubClient(["not", "an", "object"]))