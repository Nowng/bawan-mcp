"""Contract tests for the company ESG tools (D2, node ``bawan.marketdata.company-esg``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the render path
runs against a scripted local server (``tests.helpers.scripted_server``). Verifies the faithful
port of the three custom tools of ``TWSEMCPServer/tools/company/esg.py`` (the SIMPLE_ESG_TOOLS
bundle is deferred per the P2a conflict-#1 scope decision).
"""

import json

from fastmcp import FastMCP

from bawan.market_data.company import esg
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from tests.helpers import scripted_server

LOSS_FIELD = "因與反競爭行為條例相關的法律訴訟而造成的金錢損失總額(仟元)"

EXPECTED_TOOLS = {
    "get_companies_with_anticompetitive_losses",
    "get_companies_with_inclusive_finance_data",
    "get_companies_with_refineries_in_populated_areas",
}


class _StubClient:
    def fetch_data(self, endpoint, **kwargs):
        return []


class _CaptureRegistrar:
    """Duck-typed ``mcp`` that keeps each decorated tool function under its name."""

    def __init__(self):
        self.tools = {}

    def tool(self, fn):
        self.tools[fn.__name__] = fn
        return fn


# --- register_tools wiring ---


def test_register_tools_registers_exactly_three():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    esg.register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == EXPECTED_TOOLS


def _register(client):
    registrar = _CaptureRegistrar()
    esg.register_tools(registrar, client=client)
    return registrar.tools


# --- get_companies_with_anticompetitive_losses ---


def test_anticompetitive_losses_excludes_zero_and_na():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電", LOSS_FIELD: "1000", "報告年度": "113"},
        {"公司代號": "2317", "公司名稱": "鴻海", LOSS_FIELD: "0", "報告年度": "113"},
        {"公司代號": "2412", "公司名稱": "中華電", LOSS_FIELD: "N/A", "報告年度": "113"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_anticompetitive_losses"]()
    assert out == (
        "共有 1 家公司報告反競爭行為法律訴訟的金錢損失：\n\n"
        "- 台積電 (2330): 1000 千元 (報告年度: 113)\n"
    )


def test_anticompetitive_losses_empty_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_anticompetitive_losses"]()
    assert out == "目前沒有公司報告反競爭行為法律訴訟的金錢損失。"


# --- get_companies_with_inclusive_finance_data ---


def test_inclusive_finance_filters_and_renders():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電",
         "對促進小型企業及社區發展的貸放件數(件)": "5",
         "對促進小型企業及社區發展的貸放餘額(仟元)": "50000",
         "對缺少銀行服務之弱勢族群提供金融教育之參與人數(人)": "120",
         "報告年度": "113"},
        {"公司代號": "2317", "公司名稱": "鴻海",
         "對促進小型企業及社區發展的貸放件數(件)": "0",
         "對促進小型企業及社區發展的貸放餘額(仟元)": "N/A",
         "對缺少銀行服務之弱勢族群提供金融教育之參與人數(人)": "",
         "報告年度": "113"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_inclusive_finance_data"]()
    assert out == (
        "共有 1 家公司報告普惠金融相關數據：\n\n"
        "- 台積電 (2330) [報告年度: 113]\n"
        "  貸放件數: 5 件\n"
        "  貸放餘額: 50000 千元\n"
        "  金融教育參與人數: 120 人\n\n"
    )


def test_inclusive_finance_empty_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_inclusive_finance_data"]()
    assert out == "目前沒有公司報告普惠金融相關數據。"


# --- get_companies_with_refineries_in_populated_areas ---


def test_refineries_filters_and_renders():
    body = json.dumps([
        {"公司代號": "1301", "公司名稱": "台塑", "在人口密集地區的煉油廠數量(座)": "2", "報告年度": "113"},
        {"公司代號": "1303", "公司名稱": "亞灣", "在人口密集地區的煉油廠數量(座)": "0", "報告年度": "113"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_refineries_in_populated_areas"]()
    assert out == (
        "共有 1 家公司報告在人口密集地區設有煉油廠：\n\n"
        "- 台塑 (1301): 2 座 (報告年度: 113)\n"
    )


def test_refineries_empty_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_refineries_in_populated_areas"]()
    assert out == "目前沒有公司報告在人口密集地區設有煉油廠。"