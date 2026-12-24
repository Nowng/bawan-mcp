"""Contract tests for the simple market tools (D4, nodes ``bawan.marketdata.market-foreign``,
``bawan.marketdata.dividend-schedule``, ``bawan.marketdata.trading-etf`` and
``bawan.marketdata.other-tools``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the render path
runs the registered tool functions against a scripted local server (``tests.helpers.scripted_server``),
reached through a capture registrar that keeps the decorated functions. Verifies the faithful ports
of ``TWSEMCPServer/tools/market/foreign.py``, ``tools/trading/dividend_schedule.py``,
``tools/trading/etf.py`` and ``tools/other.py``.
"""

import json

from fastmcp import FastMCP

from bawan.market_data.market import register_tools as register_market_group
from bawan.market_data.market.simple import (
    register_dividend_schedule_tools,
    register_etf_tools,
    register_foreign_tools,
    register_other_tools,
    register_tools,
)
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.factory import MSG_NO_DATA
from bawan.platform.pagination import MSG_TOTAL_RECORDS
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from tests.helpers import scripted_server

SIMPLE_TOOLS = {
    "get_foreign_investment_by_industry",
    "get_dividend_rights_schedule",
    "get_etf_regular_investment_ranking",
    "get_central_depository_bond_redemption",
    "get_market_holiday_schedule",
}

MARKET_GROUP_TOOLS = SIMPLE_TOOLS | {
    "get_taiwan_island_index_history",
    "get_taiwan_50_index_history",
    "get_taiwan_total_return_index",
    "get_real_time_trading_stats",
    "get_pe_river_chart",  # P2 roadmap Task 1 (market/valuation_river.py).
} | {
    # KF-D: broker.py BROKER_TOOLS (TWSEMCPServer/tools/broker.py:9-70), node bawan.marketdata.broker-tools-batch.
    "get_broker_service_personnel",
    "get_broker_monthly_statements",
    "get_broker_income_expenditure",
    "get_broker_basic_info",
    "get_broker_electronic_trading_statistics",
    "get_broker_gender_statistics",
    "get_broker_branch_info",
    "get_brokers_offering_regular_investment",
    "get_broker_headquarters_info",
}


class _StubClient:
    def fetch_data(self, endpoint, **kwargs):
        return []

    def fetch_company_data(self, endpoint, code, **kwargs):
        return None


class _CaptureRegistrar:
    """Duck-typed ``mcp`` that keeps each decorated tool function under its name."""

    def __init__(self):
        self.tools = {}

    def tool(self, fn):
        self.tools[fn.__name__] = fn
        return fn


def _simple_tools(client):
    registrar = _CaptureRegistrar()
    register_foreign_tools(registrar, client)
    register_dividend_schedule_tools(registrar, client)
    register_etf_tools(registrar, client)
    register_other_tools(registrar, client)
    assert set(registrar.tools) == SIMPLE_TOOLS
    return registrar.tools


# --- registration (simple module + group wiring) ---


def test_register_tools_registers_exactly_five():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == SIMPLE_TOOLS
    assert all(tags == frozenset({"twse"}) for tags in registered.tags.values())


def test_market_group_registers_all_tools():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    register_market_group(registrar, client=_StubClient())
    assert set(registered.tags) == MARKET_GROUP_TOOLS


# --- market-foreign (bawan.marketdata.market-foreign) ---


def test_foreign_renders_industry_rows():
    body = json.dumps([
        {"IndustryCategory": "電器製造業", "CompanyCount": "45",
         "TotalIssuedShares": "123456789", "ForeignOwnership": "60.50"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        out = _simple_tools(client)["get_foreign_investment_by_industry"]()
    assert "電器製造業" in out
    assert "CompanyCount: 45" in out


def test_foreign_empty_returns_empty_string():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        out = _simple_tools(client)["get_foreign_investment_by_industry"]()
    assert out == ""


# --- dividend-schedule (bawan.marketdata.dividend-schedule) ---


def test_dividend_schedule_without_code_renders_all():
    body = json.dumps([
        {"公司代號": "2330", "除息日": "1140612"},
        {"公司代號": "2454", "除息日": "1140703"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        out = _simple_tools(client)["get_dividend_rights_schedule"]()
    assert "2330" in out and "1140612" in out
    assert "2454" in out and "1140703" in out


def test_dividend_schedule_with_code_returns_only_that_company():
    body = json.dumps([
        {"公司代號": "2330", "除息日": "1140612"},
        {"公司代號": "2454", "除息日": "1140703"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        out = _simple_tools(client)["get_dividend_rights_schedule"](code="2330")
    assert "2330" in out and "1140612" in out
    assert "2454" not in out


def test_dividend_schedule_empty_returns_empty_string():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        out = _simple_tools(client)["get_dividend_rights_schedule"]()
    assert out == ""


# --- trading-etf (bawan.marketdata.trading-etf) ---


def test_etf_ranking_renders_rows():
    body = json.dumps([
        {"代號": "0050", "名稱": "元大臺灣50", "戶數": "100000"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        out = _simple_tools(client)["get_etf_regular_investment_ranking"]()
    assert "0050" in out
    assert "元大臺灣50" in out


def test_etf_empty_returns_empty_string():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        out = _simple_tools(client)["get_etf_regular_investment_ranking"]()
    assert out == ""


# --- other-tools (bawan.marketdata.other-tools) ---


def test_bond_redemption_renders_list_response():
    body = json.dumps([
        {"Name": "112中央乙期", "Code": "112102", "StartingDate": "1120720"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        out = _simple_tools(client)["get_central_depository_bond_redemption"]()
    assert MSG_TOTAL_RECORDS.format(count=1, data_type="中央登錄公債補息資料") in out
    assert "- 112中央乙期 (112102): StartingDate 1120720" in out


def test_bond_redemption_empty_returns_no_data_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        out = _simple_tools(client)["get_central_depository_bond_redemption"]()
    assert out == MSG_NO_DATA.format(data_type="中央登錄公債補息")


def test_holiday_schedule_renders_entries():
    body = json.dumps([
        {"Name": "春節期間", "Date": "1150214", "Weekday": "星期六", "Description": "調整放假"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        out = _simple_tools(client)["get_market_holiday_schedule"]()
    assert MSG_TOTAL_RECORDS.format(count=1, data_type="有價證券集中交易市場開（休）市日期") in out
    assert "- 1150214 (星期六) 春節期間: 調整放假" in out


def test_holiday_schedule_empty_returns_no_data_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        out = _simple_tools(client)["get_market_holiday_schedule"]()
    assert out == MSG_NO_DATA.format(data_type="有價證券集中交易市場開（休）市日期")
