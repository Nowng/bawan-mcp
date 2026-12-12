"""Offline tests for bawan/sources/mis/stock_info.py — MIS realtime-quote client.

Spec: bawan.marketdata.realtime-quote.
Faithful port of TWSEMCPServer/tools/realtime/stock_info.py (fetch + parse layer only;
presentation belongs to the tool layer).
"""
from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.sources.mis.stock_info import MIS_URL, Quote, realtime_quotes


def _fixture(name: str) -> dict:
    return json.loads(
        (Path(__file__).parent.parent / "fixtures" / "mis" / name).read_text(encoding="utf-8")
    )


class _ReplayClient:
    """Stub that replays a list of canned replies in order, recording each call."""

    def __init__(self, replies):
        self._replies = list(replies)
        self.json_calls = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.json_calls.append({"url": url, "params": params, "cache_ttl": cache_ttl})
        return self._replies.pop(0)


def test_parses_tse_quote():
    client = _ReplayClient([_fixture("get_stock_info_tse.json")])
    quotes = realtime_quotes(client, ["2330"])
    assert len(quotes) == 1
    q = quotes[0]
    assert q.code == "2330"
    assert q.name == "台積電"
    assert q.price == Decimal("2440.00")
    assert q.open == Decimal("2395.00")
    assert q.high == Decimal("2440.00")
    assert q.low == Decimal("2390.00")
    assert q.prev_close == Decimal("2395.00")
    assert q.upper == Decimal("2634.00")
    assert q.lower == Decimal("2156.00")
    assert q.volume == 31855
    assert q.date == "20261001"
    assert q.time == "13:30:00"
    assert q.market == "上市"
    # 2330 was found in the tse call → no otc retry
    assert len(client.json_calls) == 1


def test_otc_retry_merges_missing():
    client = _ReplayClient(
        [_fixture("get_stock_info_tse.json"), _fixture("get_stock_info_otc.json")]
    )
    quotes = realtime_quotes(client, ["2330", "6547"])
    assert len(quotes) == 2
    by_code = {q.code: q for q in quotes}
    assert "2330" in by_code and "6547" in by_code
    otc = by_code["6547"]
    assert otc.name == "高端疫苗"
    assert otc.price == Decimal("55.40")
    assert otc.prev_close == Decimal("55.10")
    assert otc.volume == 2140
    assert otc.market == "上櫃"
    assert len(client.json_calls) == 2


def test_placeholder_dropped():
    # The tse reply carries a placeholder {"c": "", ...}; it must never become a Quote.
    client = _ReplayClient(
        [_fixture("get_stock_info_tse.json"), _fixture("get_stock_info_otc.json")]
    )
    quotes = realtime_quotes(client, ["2330", "6547"])
    assert all(q.code for q in quotes)  # no empty code
    assert len(quotes) == 2  # placeholder did not inflate the count


def test_request_shape_tse():
    client = _ReplayClient(
        [_fixture("get_stock_info_tse.json"), _fixture("get_stock_info_otc.json")]
    )
    realtime_quotes(client, ["2330", "6547"])
    first = client.json_calls[0]
    assert first["url"] == MIS_URL
    assert first["params"] == {"ex_ch": "tse_2330.tw|tse_6547.tw", "json": 1, "delay": 0}


def test_request_shape_otc_retry_only_missing():
    client = _ReplayClient(
        [_fixture("get_stock_info_tse.json"), _fixture("get_stock_info_otc.json")]
    )
    realtime_quotes(client, ["2330", "6547"])
    second = client.json_calls[1]
    # Only the missing code (6547) is retried via the otc_ prefix.
    assert second["params"] == {"ex_ch": "otc_6547.tw", "json": 1, "delay": 0}


def test_five_level_order_book_parsed():
    client = _ReplayClient([_fixture("get_stock_info_tse.json")])
    q = realtime_quotes(client, ["2330"])[0]
    assert q.asks == ("2440.5", "2441.0", "2441.5")
    assert q.ask_volumes == ("1000", "2000", "1500")
    assert q.bids == ("2440.0", "2439.5", "2439.0")
    assert q.bid_volumes == ("1500", "800", "1200")


def test_no_otc_call_when_all_found():
    client = _ReplayClient([_fixture("get_stock_info_tse.json")])
    quotes = realtime_quotes(client, ["2330"])
    assert len(quotes) == 1
    assert len(client.json_calls) == 1  # single tse call, no otc retry