"""Contract tests for the MOPS insiders tools (node ``bawan.chips.mops-insiders-tools``).

Pins the reference behaviour of TWSEMCPServer/tools/mops/insiders.py: the stapap1/query6_1
rendering (byte-exact), the ``period()`` year/month contract (both-or-neither, 1–12, 西元→民國
via ``to_roc_year``), the ``changed`` filter with its empty-result hint, and the
``MAX_OUTPUT_ROWS`` truncation. Offline: a stub client records ``fetch_json`` calls and replays
the canned MOPS fixtures (``tests/fixtures/mops/``) through the real source gateway, exactly the
seam the ported tool calls it through.
"""

import asyncio
import json
from pathlib import Path
from typing import Any, Dict, List

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.chips import insiders
from bawan.platform.registry import RegisteredTools, ToolRegistrar

TOOL_NAMES = {"get_company_board_shareholdings", "get_company_insider_holding_changes"}
_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "mops"

BOARD_OUT = (
    "【台積電(2330) 董監事持股餘額明細 民國115年09月】\n"
    "欄位: 選任時持股 | 目前持股 | 設質股數 | 設質股數佔持股比例 | "
    "配偶、未成年子女及利用他人名義持有部份 內部人關係人目前持股合計 | "
    "配偶、未成年子女及利用他人名義持有部份 設質股數 | "
    "配偶、未成年子女及利用他人名義持有部份 設質比例\n"
    "\n"
    "董事長本人 魏哲家: 6,392,834 | 7,656,724 | 1,600,000 | 20.89% | 700,261 | 0 | 0.00%\n"
    "董事本人 行政院國家發展基金管理會: 1,653,709,980 | 1,653,709,980 | 0 | 0.00% | 0 | 0 | 0.00%\n"
    "\n"
    "持股合計（持股 | 設質股數 | 設質比例）:\n"
    "  非獨立董事: 1,685,839,379 | 1,600,000 | 0.09%\n"
    "  獨立董監合計: 126,826 | 0 | 0.00%\n"
    "備註：該公司未設置 協理及相當等級者\n"
    "未設置經理人之理由： 無"
)
BOARD_406 = "查無 9999 的董監事持股資料（代號可能有誤，或該月份尚未申報）"
CHANGES_OUT = (
    "【台積電(2330) 內部人持股異動 民國115年09月】（共 2 位申報人，本月有異動 1 位）\n"
    "\n"
    "董事長本人 魏哲家（普通股）| 上月持股:7,452,349 → 本月持股:7,656,724 | "
    "累計設質:1,600,000 | 本月增加 自有股數(其它原因－不含私募):204,375"
)
CHANGES_ALL_OUT = CHANGES_OUT + (
    "\n"
    "董事長本人之配偶及未成年子女（普通股）| 上月持股:700,261 → 本月持股:700,261 | 累計設質:0"
)
CHANGES_406 = "查無 9999 的內部人持股異動資料（代號可能有誤，或該月份尚未申報）"
NO_CHANGE_OUT = (
    "【台積電(2330) 內部人持股異動 民國115年09月】（共 2 位申報人，本月有異動 0 位）\n"
    "本月沒有任何內部人持股異動（only_changed=False 可列出全部申報人目前持股）"
)
NO_CHANGE_ALL_OUT = (
    "【台積電(2330) 內部人持股異動 民國115年09月】（共 2 位申報人，本月有異動 0 位）\n"
    "\n"
    "董事長本人 魏哲家（普通股）| 上月持股:7,452,349 → 本月持股:7,656,724 | 累計設質:1,600,000\n"
    "董事長本人之配偶及未成年子女（普通股）| 上月持股:700,261 → 本月持股:700,261 | 累計設質:0"
)
CAP_NOTE = "僅顯示前 200 筆（請縮小查詢範圍）"
BOTH_OR_NEITHER = "請同時指定 year 與 month，或兩者都留空查詢最新月份"
MONTH_RANGE = "month 必須是 1～12"


class _StubClient:
    """Records fetch_json calls and replays canned MOPS envelopes per api name."""

    def __init__(self, routes: Dict[str, Any]):
        self._routes = routes
        self.calls: List[Dict[str, Any]] = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.calls.append({"url": url, "json_body": json_body, "cache_ttl": cache_ttl})
        return self._routes[url.rsplit("/", 1)[-1]]


def _fixture(name: str) -> Dict[str, Any]:
    return json.loads((_FIXTURES / name).read_bytes().decode("utf-8"))


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"mops"}), registered=registered)
    insiders.register_tools(registrar, client=client)
    return mcp, registered


def _tool(mcp, name):
    return asyncio.run(mcp.get_tool(name))


def _fn(mcp, name):
    return _tool(mcp, name).fn


# --- registration & schema ---


def test_registers_exactly_the_two_tools():
    _, registered = _register(_StubClient({"stapap1": _fixture("stapap1.json")}))
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"mops"}) for tags in registered.tags.values())
    assert registered.structured == set()


def test_board_tool_schema():
    mcp, _ = _register(_StubClient({"stapap1": _fixture("stapap1.json")}))
    params = _tool(mcp, "get_company_board_shareholdings").parameters
    assert params["required"] == ["code"]
    props = params["properties"]
    assert set(props) == {"code", "year", "month"}
    assert props["code"]["type"] == "string"
    assert props["year"]["default"] == "" and props["month"]["default"] == ""


def test_changes_tool_schema():
    mcp, _ = _register(_StubClient({"query6_1": _fixture("query6_1.json")}))
    params = _tool(mcp, "get_company_insider_holding_changes").parameters
    assert params["required"] == ["code"]
    props = params["properties"]
    assert set(props) == {"code", "year", "month", "only_changed"}
    assert props["year"]["default"] == "" and props["month"]["default"] == ""
    assert props["only_changed"]["default"] is True
    assert props["only_changed"]["type"] == "boolean"


# --- module constants ---


def test_total_labels_are_the_seven_stapap1_keys():
    assert insiders.TOTAL_LABELS == {
        "nonIndependentDirector": "非獨立董事",
        "independentDirector": "獨立董事",
        "nonIndependentSupervisor": "非獨立監察人",
        "independentSupervisor": "獨立監察人",
        "nonIndependentDirectorSupervisor": "非獨立董監合計",
        "independentDirectorSupervisor": "獨立董監合計",
        "allDirectorSupervisor": "全體董監合計",
    }


def test_max_output_rows():
    assert insiders.MAX_OUTPUT_ROWS == 200


# --- period() ---


@pytest.mark.parametrize(("year", "month", "expected"), [
    ("", "", (None, None)),
    ("2026", "9", (115, 9)),
    ("2026", "09", (115, 9)),
    ("115", "9", (115, 9)),
    ("115", "12", (115, 12)),
    ("2010", "1", (99, 1)),
])
def test_period(year, month, expected):
    assert insiders.period(year, month) == expected


@pytest.mark.parametrize(("year", "month"), [("2026", ""), ("", "9")])
def test_period_requires_both_or_neither(year, month):
    with pytest.raises(ToolError, match=BOTH_OR_NEITHER):
        insiders.period(year, month)


@pytest.mark.parametrize("month", ["0", "13", "-1"])
def test_period_month_must_be_1_to_12(month):
    with pytest.raises(ToolError, match=MONTH_RANGE):
        insiders.period("2026", month)


# --- board shareholdings rendering ---


def test_board_shareholdings_latest_renders_byte_exact():
    mcp, _ = _register(_StubClient({"stapap1": _fixture("stapap1.json")}))
    assert _fn(mcp, "get_company_board_shareholdings")("2330") == BOARD_OUT


def test_board_shareholdings_specific_month_asks_for_the_roc_period():
    client = _StubClient({"stapap1": _fixture("stapap1.json")})
    mcp, _ = _register(client)
    assert _fn(mcp, "get_company_board_shareholdings")("2330", year="2026", month="9") == BOARD_OUT
    call = client.calls[0]
    assert call["url"] == "https://mops.twse.com.tw/mops/api/stapap1"
    assert call["json_body"] == {"companyId": "2330", "dataType": "2", "year": "115",
                                 "month": "09", "subsidiaryCompanyId": ""}
    assert call["cache_ttl"] == 600


def test_board_shareholdings_no_data_has_its_own_message():
    mcp, _ = _register(_StubClient({"stapap1": {"code": 406, "message": "查無相符資料", "result": None}}))
    assert _fn(mcp, "get_company_board_shareholdings")("9999") == BOARD_406


def test_board_shareholdings_strips_the_code():
    client = _StubClient({"stapap1": _fixture("stapap1.json")})
    mcp, _ = _register(client)
    _fn(mcp, "get_company_board_shareholdings")(" 2330 ")
    assert client.calls[0]["json_body"]["companyId"] == "2330"


def test_board_shareholdings_truncates_at_max_output_rows():
    many = _fixture("stapap1.json")
    rows = []
    for i in range(205):
        r = list(many["result"]["parentCompany"]["data"][0])
        r[0] = f"內部人{i}"
        r[1] = f"某人{i}"
        rows.append(r)
    many["result"]["parentCompany"]["data"] = rows
    mcp, _ = _register(_StubClient({"stapap1": many}))
    out = _fn(mcp, "get_company_board_shareholdings")("2330")
    lines = out.splitlines()
    assert len(lines) == 210  # header + 欄位 + blank + 200 rows + cap note + totals(4) + note + reason
    assert lines[202] == "內部人199 某人199: 6,392,834 | 7,656,724 | 1,600,000 | 20.89% | 700,261 | 0 | 0.00%"
    assert lines[203] == CAP_NOTE
    assert "內部人200" not in out


# --- insider changes rendering ---


def test_insider_changes_defaults_to_only_changed():
    mcp, _ = _register(_StubClient({"query6_1": _fixture("query6_1.json")}))
    assert _fn(mcp, "get_company_insider_holding_changes")("2330") == CHANGES_OUT


def test_insider_changes_only_changed_false_lists_everyone():
    mcp, _ = _register(_StubClient({"query6_1": _fixture("query6_1.json")}))
    assert _fn(mcp, "get_company_insider_holding_changes")("2330", only_changed=False) == CHANGES_ALL_OUT


def test_insider_changes_specific_month_asks_for_the_roc_period():
    client = _StubClient({"query6_1": _fixture("query6_1.json")})
    mcp, _ = _register(client)
    _fn(mcp, "get_company_insider_holding_changes")("2330", year="115", month="9")
    call = client.calls[0]
    assert call["url"] == "https://mops.twse.com.tw/mops/api/query6_1"
    assert call["json_body"] == {"companyId": "2330", "dataType": "2", "year": "115",
                                 "month": "09", "subsidiaryCompanyId": ""}


def test_insider_changes_no_data_has_its_own_message():
    mcp, _ = _register(_StubClient({"query6_1": {"code": 406, "message": "查無相符資料", "result": None}}))
    assert _fn(mcp, "get_company_insider_holding_changes")("9999") == CHANGES_406


def _no_changes_fixture():
    q = _fixture("query6_1.json")
    for r in q["result"]["data"]:
        for i in range(8, 18):  # zero out both five-column move groups
            r[i] = 0
    return q


def test_only_changed_with_nobody_changed_returns_the_hint():
    mcp, _ = _register(_StubClient({"query6_1": _no_changes_fixture()}))
    assert _fn(mcp, "get_company_insider_holding_changes")("2330") == NO_CHANGE_OUT


def test_only_changed_false_with_nobody_changed_lists_holdings():
    mcp, _ = _register(_StubClient({"query6_1": _no_changes_fixture()}))
    assert _fn(mcp, "get_company_insider_holding_changes")("2330", only_changed=False) == NO_CHANGE_ALL_OUT


def test_insider_changes_truncates_at_max_output_rows():
    q = _fixture("query6_1.json")
    row = q["result"]["data"][0]
    rows = []
    for i in range(205):
        r = list(row)
        r[1] = f"名字{i}"
        r[8] = 100 + i
        rows.append(r)
    q["result"]["data"] = rows
    mcp, _ = _register(_StubClient({"query6_1": q}))
    out = _fn(mcp, "get_company_insider_holding_changes")("2330")
    lines = out.splitlines()
    assert len(lines) == 203  # header + blank + 200 rows + cap note
    assert lines[0] == "【台積電(2330) 內部人持股異動 民國115年09月】（共 205 位申報人，本月有異動 205 位）"
    assert lines[202] == CAP_NOTE
    assert "名字200" not in out
