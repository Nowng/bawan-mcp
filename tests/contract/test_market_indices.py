"""Contract tests for the market-indices tool group (D4, node ``bawan.marketdata.market-indices``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the endpoint
wiring is checked with a recording client and the render path runs against a scripted local
server (``tests.helpers.scripted_server``). Verifies the faithful port of
``TWSEMCPServer/tools/market/indices.py``.
"""

import json

from fastmcp import FastMCP

from bawan.market_data.market.indices import register_tools
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from tests.helpers import scripted_server

EXPECTED_TOOLS = {
    "get_taiwan_island_index_history",
    "get_taiwan_50_index_history",
    "get_taiwan_total_return_index",
}


class _StubClient:
    def fetch_latest_market_data(self, endpoint, count=None, **kwargs):
        return []


class _RecordingClient:
    """Records ``(endpoint, count)`` per call and returns one canned record."""

    def __init__(self):
        self.calls = []

    def fetch_latest_market_data(self, endpoint, count=None, **kwargs):
        self.calls.append((endpoint, count))
        return [{"Record": endpoint, "Count": str(count)}]


class _CaptureRegistrar:
    """Duck-typed ``mcp`` that keeps each decorated tool function under its name."""

    def __init__(self):
        self.tools = {}

    def tool(self, fn):
        self.tools[fn.__name__] = fn
        return fn


# --- registration ---


def test_register_tools_registers_exactly_three():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == EXPECTED_TOOLS
    assert all(tags == frozenset({"twse"}) for tags in registered.tags.values())


# --- endpoint wiring (EARS: each index tool fetches its own indicesReport, latest 20) ---


def test_each_tool_fetches_its_own_indices_report_latest_20():
    rec = _RecordingClient()
    registrar = _CaptureRegistrar()
    register_tools(registrar, client=rec)
    registrar.tools["get_taiwan_island_index_history"]()
    registrar.tools["get_taiwan_50_index_history"]()
    registrar.tools["get_taiwan_total_return_index"]()
    assert rec.calls == [
        ("/indicesReport/FRMSA", 20),
        ("/indicesReport/TAI50I", 20),
        ("/indicesReport/MFI94U", 20),
    ]


# --- render through format_multiple_records (scripted local server) ---


def test_index_history_renders_records_and_keeps_latest_20():
    records = [
        {"Date": f"11401{i:02d}", "Index": "寶島股價指數", "Price": str(i)}
        for i in range(1, 26)
    ]
    body = json.dumps(records).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        registrar = _CaptureRegistrar()
        register_tools(registrar, client=client)
        out = registrar.tools["get_taiwan_island_index_history"]()
    assert "1140125" in out       # newest kept
    assert "1140105" not in out   # count=20 drops the oldest 5 of 25
    assert "-" * 30 in out        # format_multiple_records separator
