"""Unit tests for the MOPS insiders clients (bawan/sources/mops/insiders.py: query6_1 內部人持股轉讓
+ stapap1 董監事持股). Faithful port of TWSEMCPServer/sources/mops/insiders.py. Fully offline:
canned MOPS JSON replies from tests/fixtures/mops/ replayed through a stub client; edge cases
built inline."""
import json
from pathlib import Path
from typing import Any, Dict, List

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.mops.insiders import board_holdings, insider_changes, period_body

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "mops"


def _fixture(name: str) -> Dict[str, Any]:
    return json.loads((_FIXTURES / name).read_bytes().decode("utf-8"))


class _StubClient:
    """Minimal stand-in for TWSEAPIClient recording calls and replaying canned replies."""

    def __init__(self, routes: Dict[str, Any] = None):
        self._routes = routes or {}
        self.json_calls: List[Dict[str, Any]] = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.json_calls.append({"url": url, "json_body": json_body, "cache_ttl": cache_ttl})
        reply = self._routes[url.rsplit("/", 1)[-1]]
        return reply(json_body) if callable(reply) else reply


# --- period_body -------------------------------------------------------------------

def test_period_body_latest_and_specific():
    assert period_body("2330") == {"companyId": "2330", "dataType": "1", "year": "", "month": "",
                                   "subsidiaryCompanyId": ""}
    assert period_body("2330", 115, 6) == {"companyId": "2330", "dataType": "2", "year": "115",
                                           "month": "06", "subsidiaryCompanyId": ""}


# --- insider_changes (query6_1) ------------------------------------------------------

def test_insider_changes_header():
    report = insider_changes(_StubClient({"query6_1": _fixture("query6_1.json")}), "2330", 115, 9)
    assert report.name == "台積電"
    assert report.year == "115"
    assert report.month == "09"
    assert len(report.changes) == 2


def test_insider_changes_chairman():
    report = insider_changes(_StubClient({"query6_1": _fixture("query6_1.json")}), "2330", 115, 9)
    chairman = report.changes[0]
    assert chairman.identity == "董事長本人"
    assert chairman.name == "魏哲家"
    assert chairman.last_month == 7452349
    assert chairman.this_month == 7656724
    assert chairman.pledged == 1600000
    assert chairman.changed is True
    assert chairman.moves[:2] == (("本月增加 自有股數(集中)", 0),
                                  ("本月增加 自有股數(其它原因－不含私募)", 204375))
    assert chairman.moves[-1] == ("本月減少 解除質權股數", 0)
    assert len(chairman.moves) == 10  # 本月增加 + 本月減少, five leaf columns each


def test_insider_changes_spouse_without_change():
    report = insider_changes(_StubClient({"query6_1": _fixture("query6_1.json")}), "2330", 115, 9)
    spouse = report.changes[1]
    assert spouse.name == ""  # the 姓名 cell is empty
    assert spouse.changed is False
    assert spouse.last_month == 700261
    assert spouse.this_month == 700261
    assert spouse.pledged == 0


def test_insider_changes_body_and_url():
    client = _StubClient({"query6_1": _fixture("query6_1.json")})
    insider_changes(client, "2330", 115, 9)
    assert client.json_calls[0]["url"] == "https://mops.twse.com.tw/mops/api/query6_1"
    assert client.json_calls[0]["json_body"] == {"companyId": "2330", "dataType": "2", "year": "115",
                                                 "month": "09", "subsidiaryCompanyId": ""}


# --- board_holdings (stapap1) ---------------------------------------------------------

def test_board_holdings_parsed():
    report = board_holdings(_StubClient({"stapap1": _fixture("stapap1.json")}), "2330", 115, 9)
    assert report.name == "台積電"
    assert report.yymm == "11509"
    assert report.columns == ("選任時持股", "目前持股", "設質股數", "設質股數佔持股比例",
                              "配偶、未成年子女及利用他人名義持有部份 內部人關係人目前持股合計",
                              "配偶、未成年子女及利用他人名義持有部份 設質股數",
                              "配偶、未成年子女及利用他人名義持有部份 設質比例")
    chairman = report.holdings[0]
    assert chairman.title == "董事長本人"
    assert chairman.name == "魏哲家"
    assert chairman.values == ("6,392,834", "7,656,724", "1,600,000", "20.89%", "700,261", "0", "0.00%")
    assert report.totals == {"nonIndependentDirector": ("1,685,839,379", "1,600,000", "0.09%"),
                             "independentDirectorSupervisor": ("126,826", "0", "0.00%")}
    assert report.note == "備註：該公司未設置 協理及相當等級者"
    assert report.reason == "未設置經理人之理由： 無"


def test_board_holdings_latest_body_and_url():
    client = _StubClient({"stapap1": _fixture("stapap1.json")})
    board_holdings(client, "2330")
    assert client.json_calls[0]["url"] == "https://mops.twse.com.tw/mops/api/stapap1"
    assert client.json_calls[0]["json_body"] == {"companyId": "2330", "dataType": "1", "year": "",
                                                 "month": "", "subsidiaryCompanyId": ""}


# --- edge cases ------------------------------------------------------------------------

def test_empty_data_returns_none():
    no_changes = {"code": 200, "message": "查詢成功", "result": {"data": []}}
    assert insider_changes(_StubClient({"query6_1": no_changes}), "2330") is None
    no_parent = {"code": 200, "message": "查詢成功", "result": {"parentCompany": {}}}
    assert board_holdings(_StubClient({"stapap1": no_parent}), "2330") is None


def test_missing_move_columns_raise_upstream_format_error():
    reply = {"code": 200, "message": "查詢成功", "result": {
        "titles": [{"main": name} for name in
                   ("身份別", "姓名", "持股種類", "上月實際持有股數", "本月實際自有持有股數", "截至本月底累計設質")],
        "data": [["董事長本人", "魏哲家", "普通股", "1", "2", "3"]]}}
    with pytest.raises(UpstreamFormatError, match="找不到「本月增加」「本月減少」欄位"):
        insider_changes(_StubClient({"query6_1": reply}), "2330")


def test_row_width_mismatch_raises_upstream_format_error():
    reply = {"code": 200, "message": "查詢成功", "result": {
        "titles": [{"main": name} for name in
                   ("身份別", "姓名", "持股種類", "上月實際持有股數", "本月實際自有持有股數", "截至本月底累計設質")],
        "data": [["董事長本人", "魏哲家", "普通股", "1", "2"]]}}  # one cell short
    with pytest.raises(UpstreamFormatError, match="資料列與 titles 對不上"):
        insider_changes(_StubClient({"query6_1": reply}), "2330")
