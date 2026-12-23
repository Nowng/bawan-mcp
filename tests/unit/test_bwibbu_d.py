"""Unit tests for the BWIBBU_d source client (bawan/sources/twse/bwibbu_d.py).

Faithful port of TWSEMCPServer/sources/twse/bwibbu_d.py. Offline: the stub client replays the
canned reply from tests/fixtures/twse/bwibbu_d.json (upstream-verified shape: 股利年度 arrives as a
JSON number, loss-making companies print 本益比 "-"). Spec: bawan.marketdata.bwibbu-d.
"""
import json
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.caching import day_cache_ttl
from bawan.sources.twse.bwibbu_d import (
    BWIBBU_D_URL,
    Valuation,
    ValuationReport,
    valuation_ratios,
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

def test_valuation_report_types_the_fixture():
    client = _StubClient(_fixture("bwibbu_d.json"))
    report = valuation_ratios(client, "20260930")
    assert isinstance(report, ValuationReport)
    assert report.found and report.stat == "OK"
    assert report.date == "20260930"
    assert report.title == "115年09月30日 個股日本益比、殖利率及股價淨值比"
    tsmc, loss = report.valuations
    assert tsmc == Valuation(code="2330", name="台積電", close=Decimal("2480.00"),
                             dividend_yield=Decimal("0.89"), dividend_year="114",
                             pe=Decimal("28.75"), pb=Decimal("10.00"), fiscal="115/2")
    # 股利年度 arrives as a JSON number; 本益比 "-" (loss-making) parses to None
    assert loss.code == "1101" and loss.name == "台泥"
    assert loss.dividend_year == "114"
    assert loss.pe is None


def test_request_shape_with_and_without_date():
    client = _StubClient(_fixture("bwibbu_d.json"))
    valuation_ratios(client, "20260930")
    call = client.calls[0]
    assert call["url"] == BWIBBU_D_URL
    assert call["params"] == {"response": "json", "selectType": "ALL", "date": "20260930"}
    assert call["cache_ttl"] == day_cache_ttl("20260930")
    valuation_ratios(client)
    assert client.calls[1]["params"] == {"response": "json", "selectType": "ALL"}
    assert client.calls[1]["cache_ttl"] == day_cache_ttl("")


# --- edge cases -------------------------------------------------------------------------

def test_nothing_to_report_keeps_twse_reason():
    resp = {"stat": "很抱歉，沒有符合條件的資料!", "date": "20261004", "title": "t"}
    report = valuation_ratios(_StubClient(resp), "20261004")
    assert (report.found, report.stat, report.date, report.valuations) == (
        False, "很抱歉，沒有符合條件的資料!", "20261004", [])


def test_ok_without_data_is_an_empty_report():
    report = valuation_ratios(_StubClient({"stat": "OK", "date": "20260930", "title": "t"}), "20260930")
    assert (report.found, report.valuations) == (True, [])


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="BWIBBU_d"):
        valuation_ratios(_StubClient([1, 2]), "20260930")
