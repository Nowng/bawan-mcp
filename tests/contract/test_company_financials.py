"""Contract tests for the company financial tools (D2, node ``bawan.marketdata.company-financials``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the render path
runs against a scripted local server (``tests.helpers.scripted_server``). Verifies the faithful
port of the custom tool of ``TWSEMCPServer/tools/company/financials.py``, plus the three P3e
gap-list entries (get_company_quarterly_earnings_forecast_achievement,
get_company_quarterly_audit_variance, get_company_profitability_analysis) from the
SIMPLE_FINANCIAL_TOOLS bundle, plus the KF-D batch (node
``bawan.marketdata.company-financials-remainder-batch``): the remaining
SIMPLE_FINANCIAL_TOOLS entry (get_company_financial_reports_supervisor_acknowledgment)
deferred by the P2a conflict-#1 scope decision.
"""

import json

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.market_data.company import financials
from bawan.market_data.company.financials import profitability_sort_field
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.factory import create_company_tool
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

    def tool(self, fn=None, **kwargs):
        # P3e: factory-created spec-table tools register via ``mcp.tool(name=..., description=...)``
        # (platform/factory.py:92,125) — accept the decorator form like tests/contract/
        # test_trading_market.py::_CaptureMCP does.
        def decorate(f):
            self.tools[f.__name__] = f
            return f
        return decorate(fn) if fn is not None else decorate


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


def test_register_tools_registers_exactly_five():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    financials.register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == {
        "get_company_profitability_analysis_summary",
        # P3e gap-list entries
        "get_company_quarterly_earnings_forecast_achievement",
        "get_company_quarterly_audit_variance",
        "get_company_profitability_analysis",
        # KF-D batch: remaining SIMPLE_FINANCIAL_TOOLS entry
        "get_company_financial_reports_supervisor_acknowledgment",
    }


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


# --- P3e: spec-table gap-list entries (factory) ---


def _company_spec(name):
    return next(s for s in financials.P3E_COMPANY_TOOLS if s.name == name)


def test_earnings_forecast_achievement_renders_properties():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電", "季別": "114Q3", "財測達成情形": "達成"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = _company_spec("get_company_quarterly_earnings_forecast_achievement")
        out = create_company_tool(FastMCP("t"), spec, client=client)("2330")
    assert "公司名稱: 台積電" in out
    assert "財測達成情形: 達成" in out


def test_quarterly_audit_variance_renders_properties():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電", "差異說明": "稅務調整"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = _company_spec("get_company_quarterly_audit_variance")
        out = create_company_tool(FastMCP("t"), spec, client=client)("2330")
    assert "公司名稱: 台積電" in out
    assert "差異說明: 稅務調整" in out


def test_profitability_analysis_renders_properties():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電", "毛利率(%)": "55.2"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = _company_spec("get_company_profitability_analysis")
        out = create_company_tool(FastMCP("t"), spec, client=client)("2330")
    assert "公司名稱: 台積電" in out
    assert "毛利率(%): 55.2" in out


def test_p3e_company_tools_missing_code():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = _company_spec("get_company_profitability_analysis")
        out = create_company_tool(FastMCP("t"), spec, client=client)("9999")
    assert "查無" in out and "9999" in out


# --- KF-D: the remaining SIMPLE_FINANCIAL_TOOLS entry (t187ap31_L) ---
#
# Canned rows use the endpoint's LIVE field names, probed from
# https://openapi.twse.com.tw/v1/opendata/t187ap31_L on 2026-12-16.

def test_supervisor_acknowledgment_renders_live_schema_fields():
    rows = [
        {"出表日期": "1151215", "公司代號": "1101", "公司名稱": "台泥",
         "是否設置審計委員會": "是", "出具本次財務報告審查報告書之監察人姓名": "陳註",
         "監察人實際在任席次": "3"},
        {"公司代號": "2317", "公司名稱": "鴻海"},
    ]
    body = json.dumps(rows, ensure_ascii=False).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in financials.EXTRA_COMPANY_TOOLS
                    if s.name == "get_company_financial_reports_supervisor_acknowledgment")
        out = create_company_tool(FastMCP("t"), spec, client=client)("1101")
    assert "公司名稱: 台泥" in out
    assert "出具本次財務報告審查報告書之監察人姓名: 陳註" in out
    assert "監察人實際在任席次: 3" in out
    assert "鴻海" not in out  # fetch_company_data filters to the queried code


def test_supervisor_acknowledgment_empty_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in financials.EXTRA_COMPANY_TOOLS
                    if s.name == "get_company_financial_reports_supervisor_acknowledgment")
        out = create_company_tool(FastMCP("t"), spec, client=client)("1101")
    assert out == "查無公司代號 1101的資料"
