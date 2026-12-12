"""Contract tests for the company financial tools (D2, node ``bawan.marketdata.company-financials``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the render path
runs against a scripted local server (``tests.helpers.scripted_server``). Verifies the faithful
port of the custom tool of ``TWSEMCPServer/tools/company/financials.py`` (the
SIMPLE_FINANCIAL_TOOLS bundle is deferred per the P2a conflict-#1 scope decision).
"""

import json

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.market_data.company import financials
from bawan.market_data.company.financials import profitability_sort_field
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from tests.helpers import scripted_server

NET_MARGIN = "稅後純益率(%)(稅後純益)/(營業收入)"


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


def _register(client):
    registrar = _CaptureRegistrar()
    financials.register_tools(registrar, client=client)
    return registrar.tools


def _profit_row(code, name, net_margin):
    return {
        "公司代號": code,
        "公司名稱": name,
        "年度": "114",
        "季別": "3",
        "營業收入(百萬元)": "100",
        NET_MARGIN: net_margin,
    }


# --- register_tools wiring ---


def test_register_tools_registers_exactly_one():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    financials.register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == {"get_company_profitability_analysis_summary"}


# --- sort-field mapping ---


def test_profitability_sort_field_maps_short_names():
    assert profitability_sort_field("毛利率(%)") == "毛利率(%)(營業毛利)/(營業收入)"
    assert profitability_sort_field("稅後純益率(%)") == NET_MARGIN
    # Identity entries and pass-through of full column names / unknown keys.
    assert profitability_sort_field("公司代號") == "公司代號"
    assert profitability_sort_field(NET_MARGIN) == NET_MARGIN


# --- custom sorting / pagination ---


def _three_profit_rows():
    return [
        _profit_row("2330", "台積電", "1.5"),
        _profit_row("2317", "鴻海", "20.3"),
        _profit_row("2412", "中華電", "N/A"),
    ]


def test_default_sort_is_net_margin_desc_with_na_last():
    body = json.dumps(_three_profit_rows()).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_profitability_analysis_summary"]()
    assert out.startswith(f"共有 3 筆營益分析資料 (依 {NET_MARGIN} ↓ 排序)：\n\n")
    # 20.3 > 1.5 > -inf (N/A sinks to the end).
    assert out.index("2317") < out.index("2330") < out.index("2412")
    assert "- 2317 鴻海 (114年Q3):" in out
    assert "稅後淨利率: 20.3%" in out


def test_text_sort_by_company_code_asc():
    body = json.dumps(_three_profit_rows()).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_profitability_analysis_summary"](
            order_by="公司代號", order_direction="asc"
        )
    assert "依 公司代號 ↑ 排序" in out
    assert out.index("2317") < out.index("2330") < out.index("2412")


def test_empty_returns_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_profitability_analysis_summary"]()
    assert out == "目前沒有營益分析查詢彙總表資料。"


def test_offset_out_of_range_message():
    body = json.dumps(_three_profit_rows()).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_profitability_analysis_summary"](offset=10)
    assert out == "offset=10 已超出範圍，營益分析資料共 3 筆。"


def test_limit_over_max_raises_tool_error():
    # Page(101, 0, max_limit=100) raises InvalidArgument before any fetch happens.
    with pytest.raises(ToolError, match="limit 必須介於"):
        tools = _register(_StubClient())
        tools["get_company_profitability_analysis_summary"](limit=101)