"""Contract tests for the history group's monthly/yearly tools (nodes
``bawan.marketdata.stock-monthly-yearly-history``): ``get_stock_monthly_trading`` and
``get_stock_yearly_trading``, the faithful port of ``TWSEMCPServer/tools/history/stock_monthly_yearly_history.py``.

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP``; the render path runs the registered tool functions against a
stub client that replays canned TWSE JSON (``tests/fixtures/twse/{fmsrfk,fmnptk}.json``) through a
capture registrar. The gateways call ``client.fetch_json(ABSOLUTE_URL, ...)`` and ignore
``base_url``, so ``tests.helpers.scripted_server`` cannot intercept them — the stub client is the
offline seam.
"""

import json
from pathlib import Path

from fastmcp import FastMCP

from bawan.market_data.history.monthly_yearly import register_tools
from bawan.platform.registry import RegisteredTools, ToolRegistrar

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "twse"


def _fixture(name):
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


TOOLS = {"get_stock_monthly_trading", "get_stock_yearly_trading"}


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
    register_tools(registrar, _StubClient({"FMSRFK": _fixture("fmsrfk"), "FMNPTK": _fixture("fmnptk")}))
    assert set(registrar.tools) == TOOLS
    return registrar.tools


def test_registers_exactly_two():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    register_tools(registrar, client=_StubClient({}))
    assert set(registered.tags) == TOOLS
    assert all(tags == frozenset({"twse"}) for tags in registered.tags.values())


def test_monthly_trading_renders_months():
    out = _tools()["get_stock_monthly_trading"](stock_no="2330")
    assert "114年2330 台積電" in out
    assert "114/01 | 最高:1,160.00 最低:1,055.00 加權均價:1,105.45" in out
    assert "週轉率:2.53%" in out


def test_yearly_trading_renders_years():
    out = _tools()["get_stock_yearly_trading"](stock_no="2330")
    assert "【2330 歷年成交資訊】（共 2 年）" in out
    assert "83年 | 最高:177.00（10/05） 最低:96.00（9/05） 收盤均價:159.04" in out
    assert "量:260,767,893" in out
