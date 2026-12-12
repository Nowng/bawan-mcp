"""Unit tests for the TPEx single-stock daily-trading gateway (bawan/sources/tpex/trading_stock.py).

Faithful port of TWSEMCPServer/sources/tpex/trading_stock.py. Offline: parsing tests use canned JSON
from tests/fixtures/tpex/; network tests use a stub client. Spec: bawan.marketdata.tpex-trading-stock.
"""
import copy
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.caching import month_cache_ttl
from bawan.sources.tpex.trading_stock import TRADING_STOCK_URL, trading_stock_month

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "tpex"


def _fixture(name: str):
    return json.loads((_FIXTURES / name).read_text(encoding="utf-8"))


class _StubClient:
    """Minimal stand-in for TWSEAPIClient recording calls and replaying canned replies."""

    def __init__(self, json_resp):
        self._json = json_resp
        self.json_calls = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.json_calls.append({"url": url, "params": params, "cache_ttl": cache_ttl})
        return self._json


# --- parsing ------------------------------------------------------------------------

def test_parses_fixture():
    month = trading_stock_month(_StubClient(_fixture("trading_stock.json")), "6488", 2026, 10)
    assert month.code == "6488"
    assert month.name == "環球晶"
    assert len(month.rows) == 2
    r = month.rows[0]
    assert r.day == date(2026, 10, 1)  # ROC 115/10/01
    assert r.lots == 24330  # 成交張數
    assert r.value_thousands == 26580157  # 成交仟元
    assert r.open == Decimal("1055.00")
    assert r.high == Decimal("1135.00")
    assert r.low == Decimal("1045.00")
    assert r.close == Decimal("1085.00")
    assert r.change == "50.00"  # kept exactly as published
    assert r.transactions == 39220
    r2 = month.rows[1]
    assert r2.day == date(2026, 10, 2)
    assert r2.change == "-15.00"


def test_legacy_volume_column_is_used():
    # Before 2025-01 TPEx published 成交仟股 instead of 成交張數; both map to lots.
    resp = copy.deepcopy(_fixture("trading_stock.json"))
    table = resp["tables"][0]
    i = table["fields"].index("成交張數")
    table["fields"][i] = "成交仟股"
    r = trading_stock_month(_StubClient(resp), "6488", 2026, 10).rows[0]
    assert r.lots == 24330


def test_missing_name_is_empty_string():
    resp = copy.deepcopy(_fixture("trading_stock.json"))
    resp.pop("name")
    assert trading_stock_month(_StubClient(resp), "6488", 2026, 10).name == ""


# --- request shape ---------------------------------------------------------------------

def test_passes_params_and_cache_ttl():
    client = _StubClient(_fixture("trading_stock.json"))
    trading_stock_month(client, "6488", 2026, 10)
    call = client.json_calls[0]
    assert call["url"] == TRADING_STOCK_URL
    assert call["params"] == {"code": "6488", "date": "2026/10/01", "response": "json"}
    assert call["cache_ttl"] == month_cache_ttl(2026, 10)


# --- edge cases -------------------------------------------------------------------------

def test_empty_data_returns_none():
    resp = copy.deepcopy(_fixture("trading_stock.json"))
    resp["tables"][0]["data"] = []
    assert trading_stock_month(_StubClient(resp), "6488", 2026, 10) is None


def test_bad_date_format_raises():
    resp = copy.deepcopy(_fixture("trading_stock.json"))
    resp["tables"][0]["data"][0][0] = "20261001"
    with pytest.raises(UpstreamFormatError):
        trading_stock_month(_StubClient(resp), "6488", 2026, 10)


def test_row_length_mismatch_raises():
    resp = copy.deepcopy(_fixture("trading_stock.json"))
    resp["tables"][0]["data"][0] = resp["tables"][0]["data"][0][:-1]
    with pytest.raises(UpstreamFormatError):
        trading_stock_month(_StubClient(resp), "6488", 2026, 10)


def test_missing_tables_raises():
    with pytest.raises(UpstreamFormatError):
        trading_stock_month(_StubClient({"date": "20261001", "stat": "ok"}), "6488", 2026, 10)
