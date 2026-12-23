"""Unit tests for the TPEx insti/qfii foreign-holding source client (bawan/sources/tpex/qfii.py).

Faithful port of TWSEMCPServer/sources/tpex/qfii.py. Offline: a stub client replays the
canned reply from tests/fixtures/tpex/qfii.json — no network.
"""
import json
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.tpex.qfii import (
    QFII_URL,
    OtcForeignHolding,
    OtcForeignHoldingDay,
    otc_foreign_holdings,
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


def test_otc_foreign_holdings_parses_the_fixture():
    day = otc_foreign_holdings(_StubClient(_fixture("qfii.json")))
    assert isinstance(day, OtcForeignHoldingDay)
    assert day.date == "20250103"
    assert len(day.holdings) == 2
    first = day.holdings[0]
    assert isinstance(first, OtcForeignHolding)
    assert first.code == "8455"
    assert first.name == "大拓-KY"
    assert first.held_pct == Decimal("87.86")  # percent-string → Decimal
    second = day.holdings[1]
    assert second.code == "8454"
    assert second.note == "已達上限"


def test_request_shape():
    client = _StubClient(_fixture("qfii.json"))
    otc_foreign_holdings(client)
    call = client.calls[0]
    assert call["url"] == QFII_URL
    assert call["params"] == {"response": "json"}


def test_empty_reply_is_an_empty_day():
    empty = {"stat": "ok", "tables": [{"fields": [], "data": []}]}
    day = otc_foreign_holdings(_StubClient(empty))
    assert day.date == ""
    assert day.holdings == []


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="qfii"):
        otc_foreign_holdings(_StubClient(["not", "an", "object"]))
