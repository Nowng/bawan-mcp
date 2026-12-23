"""Unit tests for bawan/sources/twse/mi_margn.py (port of TWSEMCPServer/sources/twse/mi_margn.py).

Offline over tests/helpers.scripted_server: the module URL constant is pointed at the local
server so the real TWSEAPIClient transport is exercised on the wire. Canned replies mirror the
published MI_MARGN two-table envelope (信用交易統計 + 融資融券彙總 with 股票/融資/融券 groups).
Spec: bawan.chips.mi-margn.
"""
import json

import pytest

from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.errors import UpstreamFormatError
from bawan.sources.twse import mi_margn as mod
from tests.helpers import scripted_server

URL_PATH = "/exchangeReport/MI_MARGN"

SUMMARY_TABLE = {
    "title": "114年01月03日 信用交易統計",
    "fields": ["項目", "買進", "賣出", "現金(券)償還", "前日餘額", "今日餘額"],
    "data": [
        ["融資(交易單位)", "209,142", "218,874", "4,722", "8,738,199", "8,723,745"],
        ["融券(交易單位)", "12,001", "13,220", "1,100", "310,222", "309,103"],
        ["融資金額(仟元)", "20,914,200", "21,887,400", "472,200", "873,819,900", "872,374,500"],
    ],
}
DETAIL_TABLE = {
    "title": "114年01月03日 融資融券彙總 (全部)",
    "groups": [{"title": "股票", "span": 2}, {"title": "融資", "span": 6}, {"title": "融券", "span": 6},
               {"title": "", "span": 1}, {"title": "", "span": 1}],
    "fields": ["代號", "名稱", "買進", "賣出", "現金償還", "前日餘額", "今日餘額", "次一營業日限額",
               "買進", "賣出", "現券償還", "前日餘額", "今日餘額", "次一營業日限額", "資券互抵", "註記"],
    "data": [
        ["0050", "元大台灣50", "22", "41", "0", "929", "910", "554,750", "5", "11", "0", "211", "217",
         "554,750", "0", " "],
        ["2330", "台積電", "1,234", "2,345", "10", "3,456", "4,567", "8,901", "2", "3", "1", "4", "5",
         "6", "7", "OX "],
    ],
}


def _reply(tables=None, **over) -> bytes:
    resp = {"stat": "OK", "date": "20250103",
            "tables": [SUMMARY_TABLE, DETAIL_TABLE] if tables is None else tables}
    resp.update(over)
    return json.dumps(resp, ensure_ascii=False).encode("utf-8")


def _client(monkeypatch, base_url: str) -> TWSEAPIClient:
    monkeypatch.setattr(mod, "MI_MARGN_URL", base_url + URL_PATH)
    return TWSEAPIClient(request_interval=0)


# --- happy path ---------------------------------------------------------------------------

def test_margin_balances_parses_both_tables():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, srv):
        day = mod.margin_balances(_client(mp, base_url), "20250103")
    assert day is not None
    assert day.date == "20250103"
    assert day.totals == [
        mod.CreditTotal(item="融資(交易單位)", buy=209142, sell=218874, repaid=4722,
                        previous=8738199, today=8723745),
        mod.CreditTotal(item="融券(交易單位)", buy=12001, sell=13220, repaid=1100,
                        previous=310222, today=309103),
        mod.CreditTotal(item="融資金額(仟元)", buy=20914200, sell=21887400, repaid=472200,
                        previous=873819900, today=872374500),
    ]
    assert len(day.balances) == 2
    tsmc = day.balances[1]
    assert tsmc.code == "2330"
    assert tsmc.name == "台積電"
    assert tsmc.margin == mod.CreditSide(buy=1234, sell=2345, repaid=10, previous=3456,
                                         today=4567, next_day_limit=8901)
    assert tsmc.short == mod.CreditSide(buy=2, sell=3, repaid=1, previous=4, today=5,
                                        next_day_limit=6)
    assert tsmc.offset == 7
    # 註記 is kept as published, padded — no strip in the reference
    assert tsmc.note == "OX "
    assert day.balances[0].note == " "
    (request,) = srv.state["requests"]
    assert request["method"] == "GET"
    assert request["path"] == f"{URL_PATH}?response=json&selectType=ALL&date=20250103"


def test_request_shape_without_date():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, srv):
        mod.margin_balances(_client(mp, base_url))
    (request,) = srv.state["requests"]
    assert request["path"] == f"{URL_PATH}?response=json&selectType=ALL"


# --- None / degraded paths (reference has them) --------------------------------------------

def test_stat_not_ok_is_none():
    body = _reply(stat="很抱歉，沒有符合條件的資料!", tables=[])
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, body, "application/json")) as (base_url, _srv):
        assert mod.margin_balances(_client(mp, base_url), "20250103") is None


def test_detail_table_missing_without_other_data_is_empty_balances():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(tables=[SUMMARY_TABLE]), "application/json")) as (base_url, _srv):
        day = mod.margin_balances(_client(mp, base_url), "20250103")
    assert day is not None
    assert day.balances == []
    assert len(day.totals) == 3


def test_detail_table_missing_with_other_data_raises():
    summary_no_data = dict(SUMMARY_TABLE, data=[])
    other = {"title": "x", "fields": ["項目"], "data": [["有資料"]]}
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(tables=[summary_no_data, other]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="找不到個股明細表"):
            mod.margin_balances(_client(mp, base_url), "20250103")


# --- error paths ---------------------------------------------------------------------------

def test_non_object_reply_raises():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, b'["not", "an", "object"]', "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="MI_MARGN 回應不是 JSON 物件"):
            mod.margin_balances(_client(mp, base_url), "20250103")


def test_summary_row_width_mismatch_raises():
    bad = dict(SUMMARY_TABLE, data=[["融資(交易單位)", "1", "2"]])
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(tables=[bad, DETAIL_TABLE]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="信用交易統計列有 3 欄"):
            mod.margin_balances(_client(mp, base_url), "20250103")


def test_detail_row_width_mismatch_raises():
    bad = dict(DETAIL_TABLE, data=[["2330", "台積電"]])
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(tables=[SUMMARY_TABLE, bad]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="資料列有 2 欄，欄位有 16 個"):
            mod.margin_balances(_client(mp, base_url), "20250103")


def test_groups_span_mismatch_raises():
    bad = dict(DETAIL_TABLE, groups=[{"title": "股票", "span": 2}])
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(tables=[SUMMARY_TABLE, bad]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="groups 與 fields 對不上"):
            mod.margin_balances(_client(mp, base_url), "20250103")
