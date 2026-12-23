"""Unit tests for the TPEx bulletin/exDailyQ ex-rights source client (bawan/sources/tpex/ex_daily_q.py).

Faithful port of TWSEMCPServer/sources/tpex/ex_daily_q.py. Offline: a stub client replays the
canned reply from tests/fixtures/tpex/ex_daily_q.json — no network.
"""
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.tpex.ex_daily_q import (
    EX_DAILY_Q_URL,
    OtcExRightReport,
    OtcExRightResult,
    otc_exright_results,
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


def test_otc_exright_results_parses_the_fixture():
    report = otc_exright_results(_StubClient(_fixture("ex_daily_q.json")))
    assert isinstance(report, OtcExRightReport)
    assert report.stat == "ok"
    assert report.period == "20250101~20251231"
    assert len(report.results) == 2
    first = report.results[0]
    assert isinstance(first, OtcExRightResult)
    assert first.day == date(2025, 12, 31)
    assert first.code == "6561"
    assert first.name == "是方"
    assert first.close_before == Decimal("392.50")
    assert first.dividend == Decimal("6.600000")
    assert first.kind == "除息"


def test_request_shape():
    client = _StubClient(_fixture("ex_daily_q.json"))
    otc_exright_results(client)
    call = client.calls[0]
    assert call["url"] == EX_DAILY_Q_URL
    assert call["params"] == {"response": "json"}


def test_empty_reply_is_an_empty_report():
    empty = {"stat": "ok", "tables": [{"fields": [], "data": []}]}
    report = otc_exright_results(_StubClient(empty))
    assert isinstance(report, OtcExRightReport)
    assert report.period == ""
    assert report.results == []


def test_quiet_stat_returns_report_not_error():
    quiet = {"stat": "很抱歉，查無資料", "tables": [{"fields": [], "data": []}]}
    report = otc_exright_results(_StubClient(quiet))
    assert report.stat == "很抱歉，查無資料"
    assert report.results == []


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="exDailyQ"):
        otc_exright_results(_StubClient(["not", "an", "object"]))
