"""Unit tests for bawan/sources/twse/twtb4u.py (port of TWSEMCPServer/sources/twse/twtb4u.py).

Offline over tests/helpers.scripted_server: the module URL constant is pointed at the local
server so the real TWSEAPIClient transport is exercised on the wire. Canned replies mirror the
published TWTB4U envelope both after the evening publication (2025-01-03) and before it
(2026-10-22: empty first table, list-only targets with the 註記 field written with a line
break); fixtures are the reference repo's own canonical ones
(TWSEMCPServer/tests/unit/test_twtb4u_gateway_unit.py:20-33). Spec: bawan.chips.twtb4u.
"""
import json
from decimal import Decimal

import pytest

from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.errors import UpstreamFormatError
from bawan.sources.twse import twtb4u as mod
from tests.helpers import scripted_server

URL_PATH = "/rwd/zh/dayTrading/TWTB4U"

SUMMARY_FIELDS = ["當日沖銷交易總成交股數", "當日沖銷交易總成交股數占市場比重%", "當日沖銷交易總買進成交金額",
                  "當日沖銷交易總買進成交金額占市場比重%", "當日沖銷交易總賣出成交金額", "當日沖銷交易總賣出成交金額占市場比重%"]
SUMMARY = ["1,336,093,000", "21.55", "126,279,376,690", "37.46", "126,483,285,690", "37.52"]
TARGET_FIELDS = ["證券代號", "證券名稱", "暫停現股賣出後現款買進當沖註記", "當日沖銷交易成交股數", "當日沖銷交易買進成交金額",
                 "當日沖銷交易賣出成交金額"]
TARGETS = [["0050", "元大台灣50", "", "269,000", "52,719,950", "52,751,400"],
           ["00400A", "主動國泰動能高息", "Y", "1,000", "15,550", "15,600"]]
# Before the evening publication: an empty first table and the list only, 註記 written with a line break.
LIST_FIELDS = ["證券代號", "證券名稱", "暫停現股賣出後\n現款買進當沖註記"]
LIST = [["00400A", "主動國泰動能高息", ""], ["2330", "台積電", "Y"]]


def _dict(summary=None, targets=None, date="20250103"):
    """A published day (the default) or, with ``summary=[]`` and list rows, the latest day before the evening."""
    summary = [SUMMARY] if summary is None else summary
    first = ({"title": "114年01月03日 當日沖銷交易統計資訊", "fields": SUMMARY_FIELDS, "data": summary}
             if summary else {})
    second = ({"title": "114年01月03日 當日沖銷交易標的及成交量值", "fields": TARGET_FIELDS, "data": TARGETS}
              if targets is None else {"title": "115年10月22日 當日沖銷交易標的", "fields": LIST_FIELDS, "data": targets})
    return {"stat": "OK", "date": date, "selectType": "All", "tables": [first, second]}


def _reply(**kwargs) -> bytes:
    return json.dumps(_dict(**kwargs), ensure_ascii=False).encode("utf-8")


def _client(monkeypatch, base_url: str) -> TWSEAPIClient:
    monkeypatch.setattr(mod, "TWTB4U_URL", base_url + URL_PATH)
    return TWSEAPIClient(request_interval=0)

# --- published day (the normal evening shape) ---------------------------------------------------

def test_published_day_becomes_typed_report():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, _srv):
        report = mod.day_trading(_client(mp, base_url), "20250103")
    assert (report.date, report.published) == ("20250103", True)
    s = report.summary
    assert (s.volume, s.volume_pct, s.buy_value, s.buy_pct, s.sell_value, s.sell_pct) == (
        1336093000, Decimal("21.55"), 126279376690, Decimal("37.46"), 126483285690, Decimal("37.52"))
    etf, suspended = report.targets
    assert (etf.code, etf.name, etf.sell_first_suspended, etf.volume, etf.buy_value, etf.sell_value) == (
        "0050", "元大台灣50", False, 269000, 52719950, 52751400)
    assert suspended.sell_first_suspended


# --- era quirk: before the evening publication (empty stats table, list-only targets,
#     註記 field name written with a line break → normalized by "".join(str(f).split())) ---------

def test_list_before_the_evening_publication():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(summary=[], targets=LIST, date="20261022"), "application/json")) as (base_url, _srv):
        report = mod.day_trading(_client(mp, base_url))
    assert (report.date, report.summary, report.published) == ("20261022", None, False)
    assert [(t.code, t.sell_first_suspended, t.volume) for t in report.targets] == [
        ("00400A", False, None), ("2330", True, None)]


def test_latest_day_omits_date():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, srv):
        mod.day_trading(_client(mp, base_url))
    (request,) = srv.state["requests"]
    assert request["method"] == "GET"
    assert request["path"] == f"{URL_PATH}?selectType=All&response=json"


# --- None / empty paths (reference has them) ----------------------------------------------------

def test_no_data_is_none():
    old = json.dumps({"stat": "查詢日期小於103年1月6日，請重新查詢!"}, ensure_ascii=False).encode("utf-8")
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, old, "application/json")) as (base_url, _srv):
        assert mod.day_trading(_client(mp, base_url), "20100104") is None
    empty = json.dumps({"stat": "OK", "tables": [{"data": []}, {"data": []}]}, ensure_ascii=False).encode("utf-8")
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, empty, "application/json")) as (base_url, _srv):
        assert mod.day_trading(_client(mp, base_url), "20260801") is None


# --- error paths -------------------------------------------------------------------------------

def test_non_object_reply_raises():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, b'["not", "an", "object"]', "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="TWTB4U 回應不是 JSON 物件"):
            mod.day_trading(_client(mp, base_url))


def test_changed_fields_are_an_error():
    renamed = _dict()
    renamed["tables"][1]["fields"] = TARGET_FIELDS[:3] + ["當沖成交股數"] + TARGET_FIELDS[4:]
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, json.dumps(renamed, ensure_ascii=False).encode("utf-8"), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="當日沖銷交易成交股數"):
            mod.day_trading(_client(mp, base_url), "20250103")
    no_code = _dict()
    no_code["tables"][1]["fields"] = ["代號"] + TARGET_FIELDS[1:]
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, json.dumps(no_code, ensure_ascii=False).encode("utf-8"), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="找不到當沖標的表"):
            mod.day_trading(_client(mp, base_url), "20250103")
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(summary=[SUMMARY[:5]]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="5 欄"):
            mod.day_trading(_client(mp, base_url), "20250103")
