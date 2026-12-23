"""Unit tests for the TPEx insti/summary institutional-amounts source client (bawan/sources/tpex/insti_summary.py).

Faithful port of TWSEMCPServer/sources/tpex/insti_summary.py. Offline: a stub client replays the
canned reply from tests/fixtures/tpex/insti_summary.json — no network.
"""
import json
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.institutional import InstitutionalAmount
from bawan.sources.tpex.insti_summary import (
    INSTI_SUMMARY_URL,
    InstitutionalSummary,
    otc_institutional_amounts,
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


def test_otc_institutional_amounts_parses_the_fixture():
    summary = otc_institutional_amounts(_StubClient(_fixture("insti_summary.json")))
    assert isinstance(summary, InstitutionalSummary)
    assert summary.date == "20250103"
    assert "三大法人" in summary.subtitle
    assert len(summary.amounts) == 8
    first = summary.amounts[0]
    assert isinstance(first, InstitutionalAmount)
    assert first.name == "外資及陸資合計"  # full-width-space prefix stripped
    assert first.buy == 20309758499
    assert first.net == 2429676500


def test_request_shape():
    client = _StubClient(_fixture("insti_summary.json"))
    otc_institutional_amounts(client)
    call = client.calls[0]
    assert call["url"] == INSTI_SUMMARY_URL
    assert call["params"] == {"type": "Daily", "prod": "1", "response": "json"}


def test_empty_reply_is_an_empty_summary():
    empty = {"stat": "ok", "tables": [{"fields": [], "data": []}]}
    summary = otc_institutional_amounts(_StubClient(empty))
    assert summary.date == ""
    assert summary.amounts == []


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="summary"):
        otc_institutional_amounts(_StubClient(["not", "an", "object"]))
