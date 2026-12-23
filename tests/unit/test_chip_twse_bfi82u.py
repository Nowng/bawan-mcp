"""Unit tests for bawan/sources/twse/bfi82u.py (port of TWSEMCPServer/sources/twse/bfi82u.py).

Offline over tests/helpers.scripted_server: the module URL constant is pointed at the local
server so the real TWSEAPIClient transport (params encoding, JSON decode) is exercised on the
wire. Canned replies mirror the published BFI82U envelope. Spec: bawan.chips.bfi82u.
"""
import json

import pytest

from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.errors import UpstreamFormatError
from bawan.sources.institutional import InstitutionalAmount
from bawan.sources.twse import bfi82u as mod
from tests.helpers import scripted_server

URL_PATH = "/rwd/zh/fund/BFI82U"


def _reply(**over) -> bytes:
    resp = {
        "stat": "OK",
        "date": "20250103",
        "title": "114年01月03日 三大法人買賣金額統計表",
        "fields": ["單位名稱", "買進金額", "賣出金額", "買賣差額"],
        "data": [
            ["外資及陸資", "10,000,000,000", "9,000,000,000", "1,000,000,000"],
            ["投信", "1,000,000,000", "2,000,000,000", "-1,000,000,000"],
            ["自營商(自行買賣)", "4,161,637,637", "4,078,689,337", "82,948,300"],
            ["合計", "15,161,637,637", "15,078,689,337", "82,948,300"],
        ],
    }
    resp.update(over)
    return json.dumps(resp, ensure_ascii=False).encode("utf-8")


def _client(monkeypatch, base_url: str) -> TWSEAPIClient:
    monkeypatch.setattr(mod, "BFI82U_URL", base_url + URL_PATH)
    return TWSEAPIClient(request_interval=0)


# --- happy path -------------------------------------------------------------------------

def test_institutional_amounts_parses_reply_values():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, srv):
        client = _client(mp, base_url)
        report = mod.institutional_amounts(client)
    assert report is not None
    assert report.date == "20250103"
    assert report.title == "114年01月03日 三大法人買賣金額統計表"
    assert report.amounts == [
        InstitutionalAmount(name="外資及陸資", buy=10000000000, sell=9000000000, net=1000000000),
        InstitutionalAmount(name="投信", buy=1000000000, sell=2000000000, net=-1000000000),
        InstitutionalAmount(name="自營商(自行買賣)", buy=4161637637, sell=4078689337, net=82948300),
        InstitutionalAmount(name="合計", buy=15161637637, sell=15078689337, net=82948300),
    ]
    (request,) = srv.state["requests"]
    assert request["method"] == "GET"
    assert request["path"] == f"{URL_PATH}?response=json&type=day"


def test_request_shape_period_and_date_params():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, srv):
        client = _client(mp, base_url)
        mod.institutional_amounts(client, period="week", date="20241230")
        mod.institutional_amounts(client, period="month", date="20241201")
    week, month = srv.state["requests"]
    assert week["path"] == f"{URL_PATH}?response=json&type=week&weekDate=20241230"
    assert month["path"] == f"{URL_PATH}?response=json&type=month&monthDate=20241201"


# --- None paths (reference has them) ------------------------------------------------------

def test_stat_not_ok_is_none():
    body = _reply(stat="很抱歉，沒有符合條件的資料!", data=[])
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, body, "application/json")) as (base_url, _srv):
        report = mod.institutional_amounts(_client(mp, base_url), period="week", date="20241227")
    assert report is None


def test_ok_with_empty_data_is_none():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(data=[]), "application/json")) as (base_url, _srv):
        assert mod.institutional_amounts(_client(mp, base_url)) is None


def test_missing_data_key_is_none():
    body = json.dumps({"stat": "OK", "date": "20250103", "title": "x",
                       "fields": ["單位名稱", "買進金額", "賣出金額", "買賣差額"]},
                      ensure_ascii=False).encode("utf-8")
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, body, "application/json")) as (base_url, _srv):
        assert mod.institutional_amounts(_client(mp, base_url)) is None


# --- error paths --------------------------------------------------------------------------

def test_non_object_reply_raises():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, b'["not", "an", "object"]', "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="BFI82U 回應不是 JSON 物件"):
            mod.institutional_amounts(_client(mp, base_url))


def test_row_width_mismatch_raises():
    body = _reply(data=[["外資及陸資", "1", "2"]])
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, body, "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="資料列有 3 欄，欄位有 4 個"):
            mod.institutional_amounts(_client(mp, base_url))


def test_missing_field_raises():
    body = _reply(fields=["單位名稱", "買進金額", "賣出金額"])
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, body, "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="欄位已變更"):
            mod.institutional_amounts(_client(mp, base_url))
