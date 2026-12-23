"""Contract tests for the market-statistics tool group (D4, node ``bawan.marketdata.market-statistics``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the render path
runs against a scripted local server (``tests.helpers.scripted_server``). Verifies the faithful
port of ``TWSEMCPServer/tools/market/statistics.py``.
"""

import json

from fastmcp import FastMCP

from bawan.market_data.market.statistics import register_tools
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.factory import MSG_NO_DATA
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from tests.helpers import scripted_server


def _stats_record(i):
    return {
        "Time": f"T{i:03d}",
        "AccBidOrders": str(i), "AccBidVolume": str(i),
        "AccAskOrders": str(i), "AccAskVolume": str(i),
        "AccTransaction": str(i), "AccTradeVolume": str(i),
        "AccTradeValue": str(i),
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


# --- registration ---


def test_register_tools_registers_exactly_one():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == {"get_real_time_trading_stats"}
    assert registered.tags["get_real_time_trading_stats"] == frozenset({"twse"})


# --- render (EARS: newest records' cumulative stats, or the no-data message) ---


def test_stats_render_latest_records():
    body = json.dumps([_stats_record(7)]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        registrar = _CaptureRegistrar()
        register_tools(registrar, client=client)
        out = registrar.tools["get_real_time_trading_stats"]()
    assert "最新5秒委託成交統計 (共 1 筆，顯示最新 1 筆):" in out
    assert "時間: T007" in out
    assert "累計委買筆數: 7" in out
    assert "累計成交金額(百萬): 7" in out


def test_stats_limit_keeps_newest_records():
    body = json.dumps([_stats_record(i) for i in range(30)]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        registrar = _CaptureRegistrar()
        register_tools(registrar, client=client)
        out = registrar.tools["get_real_time_trading_stats"](limit=5)
    assert "共 30 筆，顯示最新 5 筆" in out
    assert "T029" in out      # newest kept
    assert "T000" not in out  # oldest dropped


def test_stats_empty_returns_no_data_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        registrar = _CaptureRegistrar()
        register_tools(registrar, client=client)
        out = registrar.tools["get_real_time_trading_stats"]()
    assert out == MSG_NO_DATA.format(data_type="每5秒委託成交統計")
