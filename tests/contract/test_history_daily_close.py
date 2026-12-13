"""Contract tests for the history group's daily-close tool (node
``bawan.marketdata.all-stocks-daily-close``): ``get_stock_daily_trading``, the faithful port of
``TWSEMCPServer/tools/history/all_stocks_daily_close.py``.

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP``; the render path runs the registered tool function against a
stub client that replays canned TWSE JSON (``tests/fixtures/twse/mi_index_quote.json``) through a
capture registrar. The gateway calls ``client.fetch_json(ABSOLUTE_URL, ...)`` and ignores
``base_url``, so ``tests.helpers.scripted_server`` cannot intercept them — the stub client is the
offline seam.
"""

import json
from pathlib import Path

from fastmcp import FastMCP

from bawan.market_data.history.daily_close import register_tools
from bawan.platform.registry import RegisteredTools, ToolRegistrar

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "twse"


def _fixture(name):
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


TOOLS = {"get_stock_daily_trading"}


class _StubClient:
    """Offline seam replaying canned TWSE JSON (longest URL-substring match wins)."""

    def __init__(self, fixtures):
        self._fixtures = fixtures

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        match = None
        for key, fx in self._fixtures.items():
            if key in url and (match is None or len(key) > len(match[0])):
                match = (key, fx)
        if match is None:
            raise AssertionError(f"_StubClient: no fixture for URL {url}")
        return match[1]


class _CaptureRegistrar:
    """Duck-typed ``mcp`` that keeps each decorated tool function under its name."""

    def __init__(self):
        self.tools = {}

    def tool(self, fn):
        self.tools[fn.__name__] = fn
        return fn


def _tools():
    registrar = _CaptureRegistrar()
    register_tools(registrar, _StubClient({"MI_INDEX": _fixture("mi_index_quote")}))
    assert set(registrar.tools) == TOOLS
    return registrar.tools


def test_registers_exactly_one():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    register_tools(registrar, client=_StubClient({}))
    assert set(registered.tags) == TOOLS
    assert all(tags == frozenset({"twse"}) for tags in registered.tags.values())


def test_daily_trading_renders_market_rows():
    out = _tools()["get_stock_daily_trading"]()
    assert "【20260930 全市場每日收盤行情】（共 4 筆）" in out
    assert "2330 台積電 | 開:2,495.00 高:2,510.00 低:2,480.00 收:2,480.00 漲跌:+5.00" in out
    assert "本益比:28.75" in out
    # a down day carries the '-' sign; an unchanged day carries none
    assert "漲跌:-0.15" in out
