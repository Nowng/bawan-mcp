"""Unit tests for bawan/sources/twse/mi_qfiis.py (port of TWSEMCPServer/sources/twse/mi_qfiis.py).

Offline over tests/helpers.scripted_server: the module URL constant is pointed at the local
server so the real TWSEAPIClient transport is exercised on the wire. Canned replies mirror the
published MI_QFIIS envelope, including the pre-2009-04-30 外資 (no 陸資) field names.
Spec: bawan.chips.mi-qfiis.
"""
import json
from decimal import Decimal

import pytest

from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.errors import UpstreamFormatError
from bawan.sources.twse import mi_qfiis as mod
from tests.helpers import scripted_server

URL_PATH = "/rwd/zh/fund/MI_QFIIS"

# Current-era fields (from 2009-05-04): 12 columns, 陸資法令投資上限比率 present.
FIELDS = ["證券代號", "證券名稱", "國際證券編碼", "發行股數", "外資及陸資尚可投資股數",
          "全體外資及陸資持有股數", "外資及陸資尚可投資比率", "全體外資及陸資持股比率",
          "外資及陸資共用法令投資上限比率", "陸資法令投資上限比率",
          "與前日異動原因(註)", "最近一次上市公司申報外資及陸資持股異動日期"]
# Pre-2009-04-30 fields: 外資 naming, no 陸資法令投資上限比率 (11 columns).
OLD_FIELDS = ["證券代號", "證券名稱", "國際證券編碼", "發行股數", "外資尚可投資股數",
              "全體外資持有股數", "外資尚可投資比率", "全體外資持股比率",
              "法令投資上限比率", "與前日異動原因(註)", "最近一次上市公司申報外資持股異動日期"]
# The two ratios are JSON numbers; every other figure a string with thousands separators.
ROW = ["0050", "元大台灣50", "TW0000050004", "2,219,000,000", "2,109,833,508", "109,166,492",
       95.08, 4.91, "100.00", "100.00", "", "113/07/01"]
OLD_ROW = ["0050", "元大台灣50", "TW0000050004", "2,219,000,000", "2,109,833,508", "109,166,492",
           95.08, 4.91, "100.00", "", "98/04/28"]


def _reply(fields=None, data=None, **over) -> bytes:
    resp = {"stat": "OK", "date": "20250103", "title": "114年01月03日 外資及陸資投資持股統計",
            "fields": FIELDS if fields is None else fields,
            "data": [ROW] if data is None else data}
    resp.update(over)
    return json.dumps(resp, ensure_ascii=False).encode("utf-8")


def _client(monkeypatch, base_url: str) -> TWSEAPIClient:
    monkeypatch.setattr(mod, "MI_QFIIS_URL", base_url + URL_PATH)
    return TWSEAPIClient(request_interval=0)


# --- happy path (current era) ----------------------------------------------------------------

def test_foreign_holdings_parses_the_reply():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, srv):
        day = mod.foreign_holdings(_client(mp, base_url), "20250103")
    assert day is not None
    assert day.date == "20250103"
    (holding,) = day.holdings
    assert holding == mod.ForeignHolding(
        code="0050", name="元大台灣50", issued_shares=2219000000,
        available_shares=2109833508, held_shares=109166492,
        available_pct=Decimal("95.08"), held_pct=Decimal("4.91"), limit_pct=Decimal("100.00"),
    )
    (request,) = srv.state["requests"]
    assert request["method"] == "GET"
    assert request["path"] == f"{URL_PATH}?response=json&selectType=ALLBUT0999&date=20250103"


def test_request_shape_without_date():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, srv):
        mod.foreign_holdings(_client(mp, base_url))
    (request,) = srv.state["requests"]
    assert request["path"] == f"{URL_PATH}?response=json&selectType=ALLBUT0999"


# --- era quirk: pre-2009-04-30 外資 naming ----------------------------------------------------

def test_pre_2009_field_names_parse():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(fields=OLD_FIELDS, data=[OLD_ROW]), "application/json")) as (base_url, _srv):
        day = mod.foreign_holdings(_client(mp, base_url), "20080430")
    assert day is not None
    (holding,) = day.holdings
    assert holding.code == "0050"
    assert holding.issued_shares == 2219000000
    assert holding.available_shares == 2109833508
    assert holding.held_shares == 109166492
    assert holding.available_pct == Decimal("95.08")
    assert holding.held_pct == Decimal("4.91")
    # 法令投資上限比率 (old name) lands in limit_pct
    assert holding.limit_pct == Decimal("100.00")


# --- None / empty paths (reference has them) ---------------------------------------------------

def test_stat_not_ok_is_none():
    body = _reply(stat="很抱歉，沒有符合條件的資料!", data=[])
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, body, "application/json")) as (base_url, _srv):
        assert mod.foreign_holdings(_client(mp, base_url), "20250103") is None


def test_ok_without_rows_is_empty_day():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(data=[]), "application/json")) as (base_url, _srv):
        day = mod.foreign_holdings(_client(mp, base_url), "20250103")
    assert day is not None
    assert day.holdings == []
    assert day.date == "20250103"


# --- error paths -------------------------------------------------------------------------------

def test_non_object_reply_raises():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, b'["not", "an", "object"]', "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="MI_QFIIS 回應不是 JSON 物件"):
            mod.foreign_holdings(_client(mp, base_url), "20250103")


def test_row_width_mismatch_raises():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(data=[["0050", "元大台灣50"]]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="資料列有 2 欄，欄位有 12 個"):
            mod.foreign_holdings(_client(mp, base_url), "20250103")


def test_missing_field_raises():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(fields=["證券代號", "證券名稱"]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="欄位已變更"):
            mod.foreign_holdings(_client(mp, base_url), "20250103")
