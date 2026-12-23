"""Unit tests for bawan/sources/twse/twtasu.py (port of TWSEMCPServer/sources/twse/twtasu.py).

Offline over tests/helpers.scripted_server: the module URL constant is pointed at the local
server so the real TWSEAPIClient transport is exercised on the wire. Canned replies mirror the
published TWTASU envelope (groups/fields/rows taken from real TWSE responses of 2025-01-03);
fixtures are the reference repo's own canonical ones
(TWSEMCPServer/tests/unit/test_twtasu_gateway_unit.py:18-25). Spec: bawan.chips.twtasu.
"""
import json

import pytest

from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.errors import UpstreamFormatError
from bawan.sources.twse import twtasu as mod
from tests.helpers import scripted_server

URL_PATH = "/rwd/zh/afterTrading/TWTASU"

GROUPS = [{"start": 0, "span": 1, "title": ""}, {"start": 1, "span": 2, "title": "融券賣出成交"},
          {"start": 3, "span": 2, "title": "借券賣出成交"}]
FIELDS = ["證券名稱", "數量", "金額", "數量", "金額"]
ROWS = [["0050   元大台灣50      ", "11", "2,155,050", "0", "0"],
        ["2330   台積電          ", "0", "0", "522", "64,375,750"],
        ["合計", "21,933", "1,992,535,570", "175,773", "12,524,738,620"]]


def _reply(rows=None, groups=None, date="20250103", **extra) -> bytes:
    resp = {"stat": "OK", "date": date, "title": "114年01月03日當日融券賣出與借券賣出成交量值",
            "groups": GROUPS if groups is None else groups, "fields": FIELDS,
            "data": ROWS if rows is None else rows}
    resp.update(extra)
    return json.dumps(resp, ensure_ascii=False).encode("utf-8")


def _client(monkeypatch, base_url: str) -> TWSEAPIClient:
    monkeypatch.setattr(mod, "TWTASU_URL", base_url + URL_PATH)
    return TWSEAPIClient(request_interval=0)


# --- happy path -------------------------------------------------------------------------------

def test_rows_become_typed_sales_without_the_total():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, _srv):
        day = mod.short_lending_sales(_client(mp, base_url), "20250103")
    etf, tsmc = day.sales
    assert (day.date, day.title) == ("20250103", "114年01月03日當日融券賣出與借券賣出成交量值")
    assert (etf.code, etf.name, etf.short_volume, etf.short_value, etf.lending_volume, etf.lending_value) == (
        "0050", "元大台灣50", 11, 2155050, 0, 0)
    assert (tsmc.code, tsmc.name, tsmc.lending_volume, tsmc.lending_value) == ("2330", "台積電", 522, 64375750)


def test_columns_are_found_by_group():
    swapped = [{"start": 0, "span": 1, "title": ""}, GROUPS[2], GROUPS[1]]
    rows = [[r[0], r[3], r[4], r[1], r[2]] for r in ROWS]
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(rows, swapped), "application/json")) as (base_url, _srv):
        with_swapped = mod.short_lending_sales(_client(mp, base_url), "20250103")
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, _srv):
        straight = mod.short_lending_sales(_client(mp, base_url), "20250103")
    assert with_swapped == straight


# --- None / empty paths (reference has them) ----------------------------------------------------

def test_no_data_is_none_and_an_empty_day_has_no_sales():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(stat="查詢日期小於97年9月26日，請重新查詢!"), "application/json")) as (base_url, _srv):
        assert mod.short_lending_sales(_client(mp, base_url), "20050103") is None
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(rows=[], date="20260927"), "application/json")) as (base_url, _srv):
        day = mod.short_lending_sales(_client(mp, base_url), "20260927")
    assert day.sales == []


def test_request_parameters():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, srv):
        mod.short_lending_sales(_client(mp, base_url), "20250103")
    (request,) = srv.state["requests"]
    assert request["method"] == "GET"
    assert request["path"] == f"{URL_PATH}?response=json&date=20250103"


# --- error paths -------------------------------------------------------------------------------

def test_non_object_reply_raises():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, b'["not", "an", "object"]', "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="TWTASU 回應不是 JSON 物件"):
            mod.short_lending_sales(_client(mp, base_url), "20250103")


def test_changed_layout_are_errors():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(groups=GROUPS[:2]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="groups 與 fields 對不上"):
            mod.short_lending_sales(_client(mp, base_url), "20250103")
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(groups=GROUPS[:2] + [{"span": 2, "title": "借券賣出"}]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="借券賣出成交/數量"):
            mod.short_lending_sales(_client(mp, base_url), "20250103")
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(rows=[ROWS[0][:4]]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="4 欄"):
            mod.short_lending_sales(_client(mp, base_url), "20250103")
