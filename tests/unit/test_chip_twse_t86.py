"""Unit tests for bawan/sources/twse/t86.py (port of TWSEMCPServer/sources/twse/t86.py).

Offline over tests/helpers.scripted_server: the module URL constant is pointed at the local
server so the real TWSEAPIClient transport is exercised on the wire. Canned replies mirror the
published T86 envelope in all three historical layouts (12 fields to 2014-11-28, 16 fields
2014-12-01–2017-12-15, 19 fields since 2017-12-18); layouts and rows are the reference repo's
own canonical fixtures (TWSEMCPServer/tests/unit/test_institutional_gateways_unit.py:21-33).
Spec: bawan.chips.t86.
"""
import json

import pytest

from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.errors import UpstreamFormatError
from bawan.sources.institutional import FlowDay, InstitutionalFlow, Trades
from bawan.sources.twse import t86 as mod
from tests.helpers import scripted_server

URL_PATH = "/rwd/zh/fund/T86"


def _g(who, suffix=""):
    return [f"{who}{k}股數{suffix}" for k in ("買進", "賣出", "買賣超")]


# T86 的三種欄位格式（2012 起 12 欄 → 自營商拆自行／避險 16 欄 → 外資拆外資自營商 19 欄）
T86_19 = (["證券代號", "證券名稱"] + _g("外陸資", "(不含外資自營商)") + _g("外資自營商") + _g("投信")
          + ["自營商買賣超股數"] + _g("自營商", "(自行買賣)") + _g("自營商", "(避險)") + ["三大法人買賣超股數"])
T86_16 = (["證券代號", "證券名稱"] + _g("外資") + _g("投信")
          + ["自營商買賣超股數"] + _g("自營商", "(自行買賣)") + _g("自營商", "(避險)") + ["三大法人買賣超股數"])
T86_12 = (["證券代號", "證券名稱"] + _g("外資") + _g("投信")
          + ["自營商買賣超股數", "自營商買進股數", "自營商賣出股數", "三大法人買賣超股數"])
ROW_19 = ["2330", "台積電          ", "1,000", "300", "700", "50", "0", "50", "20", "30", "-10",
          "-5", "10", "12", "-2", "0", "3", "-3", "735"]
ROW_16 = ["2330", "台積電          ", "1,050", "300", "750", "20", "30", "-10",
          "-5", "10", "12", "-2", "0", "3", "-3", "735"]
ROW_12 = ["2330", "台積電          ", "1,050", "300", "750", "20", "30", "-10", "-5", "10", "15", "735"]


def _reply(fields, rows, **over) -> bytes:
    resp = {"stat": "OK", "date": "20260930", "title": "115年09月30日 三大法人買賣超日報",
            "fields": fields, "data": rows}
    resp.update(over)
    return json.dumps(resp, ensure_ascii=False).encode("utf-8")


def _client(monkeypatch, base_url: str) -> TWSEAPIClient:
    monkeypatch.setattr(mod, "T86_URL", base_url + URL_PATH)
    return TWSEAPIClient(request_interval=0)


# --- layout variants (the era quirks) ---------------------------------------------------------

def test_t86_current_layout_splits_foreign_and_dealer():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(T86_19, [ROW_19]), "application/json")) as (base_url, srv):
        day = mod.t86_flows(_client(mp, base_url), "ALLBUT0999", "20260930")
    assert isinstance(day, FlowDay)
    assert (day.date, day.title) == ("20260930", "115年09月30日 三大法人買賣超日報")
    f = day.flows[0]
    assert isinstance(f, InstitutionalFlow)
    assert (f.code, f.name) == ("2330", "台積電")  # 名稱去掉補位空白
    assert f.foreign_ex_dealer == Trades(1000, 300, 700) and f.foreign_dealer == Trades(50, 0, 50)
    assert f.foreign == Trades(1050, 300, 750)  # 外資合計＝兩者相加
    assert f.dealer == Trades(None, None, -5)    # 自營商合計只公布買賣超
    assert (f.dealer_self, f.dealer_hedge, f.trust, f.total_net) == (
        Trades(10, 12, -2), Trades(0, 3, -3), Trades(20, 30, -10), 735)
    assert [f.net(k) for k in ("total", "foreign", "trust", "dealer")] == [735, 750, -10, -5]
    (request,) = srv.state["requests"]
    assert request["path"] == f"{URL_PATH}?response=json&selectType=ALLBUT0999&date=20260930"


def test_t86_16_field_layout_dealer_split_foreign_not():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(T86_16, [ROW_16]), "application/json")) as (base_url, _srv):
        day = mod.t86_flows(_client(mp, base_url), "ALL", "20171003")
    f = day.flows[0]
    assert f.foreign == Trades(1050, 300, 750)
    assert f.foreign_ex_dealer is None and f.foreign_dealer is None
    assert f.dealer_self == Trades(10, 12, -2) and f.dealer_hedge == Trades(0, 3, -3)
    assert f.dealer == Trades(None, None, -5)


def test_t86_12_field_layout_dealer_full():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(T86_12, [ROW_12]), "application/json")) as (base_url, _srv):
        day = mod.t86_flows(_client(mp, base_url), "ALL", "20141003")
    f = day.flows[0]
    assert f.dealer == Trades(10, 15, -5)
    assert f.dealer_self is None and f.dealer_hedge is None
    assert f.foreign == Trades(1050, 300, 750) and f.foreign_ex_dealer is None
    assert [f.net(k) for k in ("total", "foreign", "trust", "dealer")] == [735, 750, -10, -5]


def test_columns_are_found_by_name():
    order = list(reversed(range(len(T86_19))))
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply([T86_19[i] for i in order],
                                                                          [[ROW_19[i] for i in order]]), "application/json")) as (base_url, _srv):
        shuffled = mod.t86_flows(_client(mp, base_url))
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(T86_19, [ROW_19]), "application/json")) as (base_url, _srv):
        straight = mod.t86_flows(_client(mp, base_url))
    assert shuffled.flows == straight.flows


# --- None / empty paths (reference has them) ----------------------------------------------------

def test_stat_not_ok_is_none():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(T86_19, [], stat="很抱歉，沒有符合條件的資料!"), "application/json")) as (base_url, _srv):
        assert mod.t86_flows(_client(mp, base_url), "24") is None


def test_ok_without_rows_is_empty_flow_day():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(T86_19, []), "application/json")) as (base_url, _srv):
        day = mod.t86_flows(_client(mp, base_url))
    assert day is not None
    assert day.flows == []
    assert day.date == "20260930"


def test_request_shape_latest_day_omits_date():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(T86_19, [ROW_19]), "application/json")) as (base_url, srv):
        mod.t86_flows(_client(mp, base_url))
    (request,) = srv.state["requests"]
    assert request["path"] == f"{URL_PATH}?response=json&selectType=ALLBUT0999"


# --- error paths -------------------------------------------------------------------------------

def test_non_object_reply_raises():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, b'["not", "an", "object"]', "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="T86 回應不是 JSON 物件"):
            mod.t86_flows(_client(mp, base_url))


@pytest.mark.parametrize("fields,row,match", [
    ([f if f != "投信買賣超股數" else "投信淨買股數" for f in T86_19], ROW_19, "投信買賣超股數"),
    (T86_19, ROW_19[:-1], "18 欄"),
    (T86_19, ROW_19[:18] + ["--"], "三大法人買賣超股數"),
])
def test_layout_changes_are_errors(fields, row, match):
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(fields, [row]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match=match):
            mod.t86_flows(_client(mp, base_url))
