"""Unit tests for bawan/sources/twse/bfiauu.py (port of TWSEMCPServer/sources/twse/bfiauu.py).

Offline over tests/helpers.scripted_server: the module URL constant is pointed at the local
server so the real TWSEAPIClient transport is exercised on the wire. Canned replies mirror the
published BFIAUU envelope, including the pre-2011-12-16 交割期別 seven-column layout and the
closing 總計 summary row. Spec: bawan.chips.bfiauu.
"""
import json
from decimal import Decimal

import pytest

from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.errors import UpstreamFormatError
from bawan.sources.twse import bfiauu as mod
from tests.helpers import scripted_server

URL_PATH = "/rwd/zh/block/BFIAUU"

FIELDS6 = ["證券代號", "證券名稱", "交易別", "成交價", "成交股數", "成交金額"]
DATA6 = [
    ["2308", "台達電", "配對交易", "415.84", "287,920", "119,728,653"],
    ["2330", "台積電", "盤後定價", "999.00", "1,000", "999,000"],
    ["總計", "", "", "", "1,930,000", "1,321,887,680"],
]
# Until 2011-12-16 a 交割期別 column sits between 交易別 and 成交價 (7 columns).
FIELDS7 = ["證券代號", "證券名稱", "交易別", "交割期別", "成交價", "成交股數", "成交金額"]
DATA7 = [
    ["2308", "台達電", "配對交易", "T+2日交割", "415.84", "287,920", "119,728,653"],
    ["總計", "", "", "", "", "1,930,000", "1,321,887,680"],
]


def _reply(fields=None, data=None, **over) -> bytes:
    resp = {
        "stat": "OK",
        "date": "20250103",
        "title": "114年01月03日 鉅額交易日成交資訊-單一證券",
        "fields": FIELDS6 if fields is None else fields,
        "data": DATA6 if data is None else data,
    }
    resp.update(over)
    return json.dumps(resp, ensure_ascii=False).encode("utf-8")


def _client(monkeypatch, base_url: str) -> TWSEAPIClient:
    monkeypatch.setattr(mod, "BFIAUU_URL", base_url + URL_PATH)
    return TWSEAPIClient(request_interval=0)


# --- happy path ---------------------------------------------------------------------------

def test_block_trades_parses_reply_and_skips_summary_row():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, srv):
        day = mod.block_trades(_client(mp, base_url), "20250103")
    assert day is not None
    assert day.date == "20250103"
    assert day.title == "114年01月03日 鉅額交易日成交資訊-單一證券"
    assert day.trades == [
        mod.BlockTrade(code="2308", name="台達電", kind="配對交易", price=Decimal("415.84"),
                       volume=287920, value=119728653, settlement=""),
        mod.BlockTrade(code="2330", name="台積電", kind="盤後定價", price=Decimal("999.00"),
                       volume=1000, value=999000, settlement=""),
    ]
    (request,) = srv.state["requests"]
    assert request["method"] == "GET"
    assert request["path"] == f"{URL_PATH}?response=json&date=20250103"


def test_settlement_era_layout_seven_columns():
    """交割期別 exists until 2011-12-16: found by name, every other column still lines up."""
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(fields=FIELDS7, data=DATA7), "application/json")) as (base_url, _srv):
        day = mod.block_trades(_client(mp, base_url), "20110105")
    assert day is not None
    assert day.trades == [
        mod.BlockTrade(code="2308", name="台達電", kind="配對交易", price=Decimal("415.84"),
                       volume=287920, value=119728653, settlement="T+2日交割"),
    ]


# --- None / empty paths (reference has them) -----------------------------------------------

def test_stat_not_ok_is_none():
    body = _reply(stat="很抱歉，沒有符合條件的資料!", data=[])
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, body, "application/json")) as (base_url, _srv):
        assert mod.block_trades(_client(mp, base_url), "20050101") is None


def test_ok_with_empty_data_is_empty_day():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(data=[]), "application/json")) as (base_url, _srv):
        day = mod.block_trades(_client(mp, base_url), "20250103")
    assert day is not None
    assert day.trades == []
    assert day.date == "20250103"


# --- error paths ---------------------------------------------------------------------------

def test_non_object_reply_raises():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, b'["not", "an", "object"]', "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="BFIAUU 回應不是 JSON 物件"):
            mod.block_trades(_client(mp, base_url), "20250103")


def test_row_width_mismatch_raises():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(data=[["2308", "台達電"]]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="資料列有 2 欄，欄位有 6 個"):
            mod.block_trades(_client(mp, base_url), "20250103")


def test_missing_field_raises():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(fields=["證券代號", "證券名稱"]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="欄位已變更"):
            mod.block_trades(_client(mp, base_url), "20250103")
