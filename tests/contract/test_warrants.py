"""Contract tests for the warrants tool group (D9, node ``bawan.marketdata.warrants``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the four
custom tools run against canned responses through a scripted local server
(``tests.helpers.scripted_server``) plus a capturing stand-in for ``FastMCP``. Verifies the
faithful port of ``TWSEMCPServer/tools/trading/warrants.py`` (lines 32-86 plus the module-level
``_format_warrant_summary`` helper the spec'd list mode depends on).
"""

import json

from fastmcp import FastMCP

from bawan.market_data.trading import warrants
from bawan.market_data.trading.warrants import _format_warrant_summary
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.pagination import MSG_NO_MATCHING_DATA
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from tests.helpers import scripted_server


# --- fixtures (canned responses) ---

_WARRANT_ROW = {
    "權證代號": "010001", "權證簡稱": "台積電5U", "權證類型": "認購", "類別": "券商",
    "標的證券/指數": "2330", "最新履約價格(元)/履約指數": "1.25",
    "最後交易日": "1151218", "備註": "incremental changelog that must be omitted from lists",
}
_WARRANT_ROW_2 = {
    "權證代號": "010002", "權證簡稱": "鴻海9P", "權證類型": "認售", "類別": "銀行",
    "標的證券/指數": "2317", "最新履約價格(元)/履約指數": "0.88",
    "最後交易日": "1151225", "備註": "another changelog",
}

_DAILY_ROW = {"Code": "010001", "權證簡稱": "台積電5U", "成交量": "100", "成交金額": "950000"}
_DAILY_ROW_2 = {"Code": "010002", "權證簡稱": "鴻海9P", "成交量": "50", "成交金額": "120000"}

_TRADER_COUNT_ROW = {"統計期間": "1141201", "交易人數": "1234"}

_YEARLY_ROW = {"年度": "114", "發行張數": "1000", "發行權證檔數": "250"}


# --- harness ---

class _StubClient:
    def fetch_data(self, endpoint, **kwargs):
        return []

    def fetch_company_data(self, endpoint, code, **kwargs):
        return None


class _CaptureMCP:
    """Stand-in for ``FastMCP``: records the decorated tool functions so tests can call them."""

    def __init__(self):
        self.tools = {}

    def tool(self, fn=None, **kwargs):
        def decorate(f):
            self.tools[f.__name__] = f
            return f
        return decorate(fn) if fn is not None else decorate


def _tools(client):
    cap = _CaptureMCP()
    warrants.register_tools(cap, client)
    assert len(cap.tools) == 4
    return cap.tools


def _run(body, tool_name, **kwargs):
    with scripted_server((200, json.dumps(body, ensure_ascii=False).encode(), "application/json")) as (base, _srv):
        api = TWSEAPIClient(base_url=base, user_agent="test")
        return _tools(api)[tool_name](**kwargs)


# --- _format_warrant_summary (list mode omits the 備註 changelog) ---

def test_summary_is_one_line_and_omits_note():
    out = _format_warrant_summary(_WARRANT_ROW)
    assert out.startswith("- 010001 台積電5U")
    assert "認購/券商" in out
    assert "標的: 2330" in out
    assert "最新履約價: 1.25" in out
    assert "最後交易日: 1151218" in out
    assert "備註" not in out
    assert "incremental changelog" not in out
    assert out.count("\n") == 1


# --- registration (four tools, twse tags, str-return -> no output schema) ---

def test_register_tools_registers_exactly_four():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    warrants.register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == {
        "get_warrant_basic_info",
        "get_warrant_daily_trading",
        "get_warrant_trader_count",
        "get_warrant_yearly_issuance_statistics",
    }
    assert all(tags == frozenset({"twse"}) for tags in registered.tags.values())
    assert not registered.structured


# --- get_warrant_basic_info (t187ap37_L) ---

def test_basic_info_by_code_returns_all_fields():
    out = _run([_WARRANT_ROW, _WARRANT_ROW_2], "get_warrant_basic_info", code="010001")
    assert "權證代號: 010001" in out
    assert "權證簡稱: 台積電5U" in out
    assert "備註: incremental changelog that must be omitted from lists" in out  # code mode: all fields
    assert "010002" not in out


def test_basic_info_code_not_found_returns_empty():
    out = _run([_WARRANT_ROW], "get_warrant_basic_info", code="999999")
    assert out == ""


def test_basic_info_list_omits_note_column():
    out = _run([_WARRANT_ROW, _WARRANT_ROW_2], "get_warrant_basic_info")
    assert "共有 2 筆上市權證基本資料：" in out
    assert "- 010001 台積電5U" in out
    assert "- 010002 鴻海9P" in out
    assert "incremental changelog" not in out  # the 40 MB rationale: 備註 never rendered in lists


def test_basic_info_list_empty_returns_no_matching():
    out = _run([], "get_warrant_basic_info")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="上市權證基本資料")


# --- get_warrant_daily_trading (t187ap42_L) ---

def test_daily_trading_by_code_returns_all_fields():
    out = _run([_DAILY_ROW, _DAILY_ROW_2], "get_warrant_daily_trading", code="010001")
    assert "Code: 010001" in out
    assert "成交量: 100" in out
    assert "010002" not in out


def test_daily_trading_code_not_found_returns_empty():
    out = _run([_DAILY_ROW], "get_warrant_daily_trading", code="999999")
    assert out == ""


def test_daily_trading_list_renders_default_formatter():
    out = _run([_DAILY_ROW, _DAILY_ROW_2], "get_warrant_daily_trading")
    assert "共有 2 筆上市權證每日成交資料：" in out
    assert "- Code: 010001" in out
    assert "成交量: 100" in out


# --- get_warrant_trader_count (t187ap43_L) ---

def test_trader_count_renders_records():
    out = _run([_TRADER_COUNT_ROW], "get_warrant_trader_count")
    assert "統計期間: 1141201" in out
    assert "交易人數: 1234" in out
    assert "-" * 30 in out  # record separator


def test_trader_count_empty_returns_empty_string():
    out = _run([], "get_warrant_trader_count")
    assert out == ""


# --- get_warrant_yearly_issuance_statistics (t187ap36_L) ---

def test_yearly_statistics_renders_paged_list():
    out = _run([_YEARLY_ROW], "get_warrant_yearly_issuance_statistics")
    assert "共有 1 筆上市權證年度發行量統計：" in out
    assert "- 年度: 114" in out
    assert "發行張數: 1000" in out


def test_yearly_statistics_empty_returns_no_matching():
    out = _run([], "get_warrant_yearly_issuance_statistics")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="上市權證年度發行量統計")