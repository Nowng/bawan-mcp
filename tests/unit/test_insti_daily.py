"""Unit tests for the TPEx insti/dailyTrade institutional-flow source client (bawan/sources/tpex/insti_daily.py).

Faithful port of TWSEMCPServer/sources/tpex/insti_daily.py. Offline: a stub client replays the
canned reply from tests/fixtures/tpex/insti_daily.json — no network.
"""
import json
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.institutional import FlowDay, InstitutionalFlow, Trades
from bawan.sources.tpex.insti_daily import INSTI_DAILY_URL, tpex_flows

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


def test_tpex_flows_parses_the_fixture():
    day = tpex_flows(_StubClient(_fixture("insti_daily.json")))
    assert isinstance(day, FlowDay)
    assert day.date == "20260930"
    assert day.title == "115年09月30日上櫃股票三大法人買賣明細"
    assert len(day.flows) >= 1
    tsmc = day.flows[0]
    assert isinstance(tsmc, InstitutionalFlow)
    assert tsmc.code == "2330"
    assert tsmc.name == "台積電"
    assert tsmc.foreign == Trades(buy=1050000, sell=830000, net=220000)
    assert tsmc.total_net == 285000


def test_request_shape():
    client = _StubClient(_fixture("insti_daily.json"))
    tpex_flows(client)
    call = client.calls[0]
    assert call["url"] == INSTI_DAILY_URL
    assert call["params"] == {"type": "Daily", "sect": "EW", "response": "json"}


def test_empty_reply_is_none():
    quiet = {"stat": "ok", "tables": [{"fields": [], "data": []}]}
    assert tpex_flows(_StubClient(quiet)) is None


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="dailyTrade"):
        tpex_flows(_StubClient(["not", "an", "object"]))
