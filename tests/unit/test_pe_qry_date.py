"""Unit tests for the TPEx afterTrading/peQryDate valuation source client (bawan/sources/tpex/pe_qry_date.py).

Faithful port of TWSEMCPServer/sources/tpex/pe_qry_date.py. Offline: a stub client replays the
canned reply from tests/fixtures/tpex/pe_qry_date.json — no network.
"""
import json
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.tpex.pe_qry_date import (
    PE_QRY_DATE_URL,
    OtcValuation,
    OtcValuationReport,
    otc_valuation_ratios,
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


def test_otc_valuation_ratios_parses_the_fixture():
    report = otc_valuation_ratios(_StubClient(_fixture("pe_qry_date.json")))
    assert isinstance(report, OtcValuationReport)
    assert report.date == "20250103"
    assert len(report.valuations) == 3
    first = report.valuations[0]
    assert isinstance(first, OtcValuation)
    assert first.code == "1240"
    assert first.name == "茂生農經"
    assert first.pe == Decimal("11.78")
    # a no-P/E row ("N/A") parses to None, not an error
    no_pe = next(v for v in report.valuations if v.code == "3081")
    assert no_pe.pe is None


def test_request_shape():
    client = _StubClient(_fixture("pe_qry_date.json"))
    otc_valuation_ratios(client)
    call = client.calls[0]
    assert call["url"] == PE_QRY_DATE_URL
    assert call["params"] == {"response": "json"}


def test_empty_reply_is_an_empty_report():
    empty = {"stat": "ok", "tables": [{"fields": [], "data": []}]}
    report = otc_valuation_ratios(_StubClient(empty))
    assert report.date == ""
    assert report.valuations == []


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="peQryDate"):
        otc_valuation_ratios(_StubClient(["not", "an", "object"]))
