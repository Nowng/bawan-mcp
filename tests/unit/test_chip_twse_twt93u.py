"""Unit tests for bawan/sources/twse/twt93u.py (port of TWSEMCPServer/sources/twse/twt93u.py).

Offline over tests/helpers.scripted_server: the module URL constant is pointed at the local
server so the real TWSEAPIClient transport is exercised on the wire. Canned replies mirror the
published TWT93U envelope in both the current (since 2012-03-19) and the pre-2012-03-16 借券賣出
layouts; fixtures are the reference repo's own canonical ones
(TWSEMCPServer/tests/unit/test_twt93u_gateway_unit.py:17-31). Spec: bawan.chips.twt93u.
"""
import json

import pytest

from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.errors import UpstreamFormatError
from bawan.sources.twse import twt93u as mod
from tests.helpers import scripted_server

URL_PATH = "/rwd/zh/marginTrading/TWT93U"

FIELDS = ["代號", "名稱", "前日餘額", "賣出", "買進", "現券", "今日餘額", "次一營業日限額",
          "前日餘額", "當日賣出", "當日還券", "當日調整", "當日餘額", "次一營業日可限額", "備註"]
GROUPS = [{"title": "股票", "span": 2}, {"title": "融券", "span": 6}, {"title": "借券賣出", "span": 6}, {"title": "", "span": 1}]
ROWS = [
    ["0050", "元大台灣50", "1,909,000", "48,000", "77,000", "0", "1,880,000", "283,875,000",
     "11,205,000", "0", "2,000,000", "-34,000", "9,171,000", "2,116,582", "XZ "],
    ["", "合計", "1", "1", "1", "1", "1", "0", "1", "1", "1", "1", "1", "0", " "],
]
# Until 2012-03-16: 借券賣出 is 前日餘額, 賣出, 庫存異動 (signed), 今日餘額, 可使用額度 — five columns
OLD_FIELDS = FIELDS[:8] + ["前日餘額", "賣出", "庫存異動", "今日餘額", "可使用額度", "備註"]
OLD_GROUPS = GROUPS[:2] + [{"title": "借券賣出", "span": 5}, {"title": "", "span": 1}]
OLD_ROWS = [["0015", "富邦", "0", "0", "0", "0", "0", "125,000,000", "962,000", "14,000", "-2,000", "974,000", "41,739,026", " "]]


def _reply(rows=None, fields=None, groups=None, **extra) -> bytes:
    resp = {"stat": "OK", "date": "20150105", "title": "104年01月05日 信用額度總量管制餘額表", "hints": "單位：股",
            "fields": fields or FIELDS, "groups": groups or GROUPS, "data": ROWS if rows is None else rows}
    resp.update(extra)
    return json.dumps(resp, ensure_ascii=False).encode("utf-8")


def _old_reply() -> bytes:
    return _reply(OLD_ROWS, OLD_FIELDS, OLD_GROUPS, date="20100104", title="099年01月04日 信用額度總量管制餘額表")


def _client(monkeypatch, base_url: str) -> TWSEAPIClient:
    monkeypatch.setattr(mod, "TWT93U_URL", base_url + URL_PATH)
    return TWSEAPIClient(request_interval=0)


# --- layouts (the era quirks) -------------------------------------------------------------------

def test_rows_are_read_by_group_and_name_without_the_total():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, _srv):
        day = mod.short_sale_lending_balances(_client(mp, base_url), "20150105")
    assert (day.date, day.title, len(day.rows)) == ("20150105", "104年01月05日 信用額度總量管制餘額表", 1)
    r = day.rows[0]
    assert (r.code, r.name, r.note) == ("0050", "元大台灣50", "XZ")
    assert (r.short.previous, r.short.sold, r.short.bought, r.short.today) == (1909000, 48000, 77000, 1880000)
    b = r.lending
    assert (b.previous, b.sold, b.returned, b.adjusted, b.today, b.next_day_limit) == (
        11205000, 0, 2000000, -34000, 9171000, 2116582)
    assert not b.old_layout and b.inventory_change is None and b.available is None


def test_until_2012_03_16_the_lending_group_keeps_its_own_columns():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _old_reply(), "application/json")) as (base_url, _srv):
        day = mod.short_sale_lending_balances(_client(mp, base_url), "20100104")
    b = day.rows[0].lending
    assert b.old_layout
    assert (b.previous, b.sold, b.inventory_change, b.today, b.available) == (962000, 14000, -2000, 974000, 41739026)
    assert b.returned is None and b.adjusted is None and b.next_day_limit is None


# --- None / empty paths (reference has them) ----------------------------------------------------

def test_no_data_is_none_and_an_empty_day_has_no_rows():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(stat="查詢日期小於94年7月1日，請重新查詢!", total=0), "application/json")) as (base_url, _srv):
        assert mod.short_sale_lending_balances(_client(mp, base_url), "20100104") is None
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(rows=[]), "application/json")) as (base_url, _srv):
        day = mod.short_sale_lending_balances(_client(mp, base_url), "20150105")
    assert day.rows == []


def test_request_parameters():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(), "application/json")) as (base_url, srv):
        mod.short_sale_lending_balances(_client(mp, base_url), "20150105")
    (request,) = srv.state["requests"]
    assert request["method"] == "GET"
    assert request["path"] == f"{URL_PATH}?response=json&date=20150105&selectType=ALL"


# --- error paths -------------------------------------------------------------------------------

def test_non_object_reply_raises():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, b'["not", "an", "object"]', "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="TWT93U 回應不是 JSON 物件"):
            mod.short_sale_lending_balances(_client(mp, base_url), "20150105")


def test_groups_that_do_not_cover_the_fields_or_a_renamed_column_are_errors():
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(groups=GROUPS[:3]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="groups"):
            mod.short_sale_lending_balances(_client(mp, base_url), "20150105")
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply(fields=FIELDS[:10] + ["還券"] + FIELDS[11:]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="借券賣出/當日還券"):
            mod.short_sale_lending_balances(_client(mp, base_url), "20150105")
    with pytest.MonkeyPatch.context() as mp, scripted_server((200, _reply([ROWS[0][:14]]), "application/json")) as (base_url, _srv):
        with pytest.raises(UpstreamFormatError, match="15 個"):
            mod.short_sale_lending_balances(_client(mp, base_url), "20150105")
