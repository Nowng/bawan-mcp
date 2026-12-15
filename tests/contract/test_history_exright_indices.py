"""Contract tests for the history group's ex-right / index tools (node
``bawan.marketdata.exright-day-trading-indices``): ``get_exright_results_history`` and
``get_market_index_info``, the faithful port of ``TWSEMCPServer/tools/history/exright_day_trading_indices.py``
(the twtb4u day-trading sub-tool is deferred — chips conflict #2 → P2c).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP``; the render path runs the registered tool functions against a
stub client that replays canned TWSE JSON (``tests/fixtures/twse/{twt49u,mi_index_ind}.json``)
through a capture registrar. The gateways call ``client.fetch_json(ABSOLUTE_URL, ...)`` and ignore
``base_url``, so ``tests.helpers.scripted_server`` cannot intercept them — the stub client is the
offline seam.
"""

import json
from pathlib import Path

from fastmcp import FastMCP

from bawan.market_data.history.exright_indices import register_tools
from bawan.platform.registry import RegisteredTools, ToolRegistrar

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "twse"


def _fixture(name):
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


# P3e: get_daily_day_trading_targets added (TWSEMCPServer/tools/history/
# exright_day_trading_indices.py:85-133, node bawan.marketdata.exright-day-trading-indices).
TOOLS = {"get_exright_results_history", "get_market_index_info", "get_daily_day_trading_targets"}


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
    register_tools(registrar, _StubClient({"MI_INDEX": _fixture("mi_index_ind"), "TWT49U": _fixture("twt49u")}))
    assert set(registrar.tools) == TOOLS
    return registrar.tools


def test_registers_exactly_three():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    register_tools(registrar, client=_StubClient({}))
    assert set(registered.tags) == TOOLS
    assert all(tags == frozenset({"twse"}) for tags in registered.tags.values())


def test_exright_results_renders_rows():
    out = _tools()["get_exright_results_history"](start_date="20260101", end_date="20261231")
    assert "共有 2 筆" in out
    assert "115年06月11日 | 2330 台積電 | 息" in out
    assert "前收:2,255.00 參考價:2,248.99" in out


def test_market_index_info_major_filter():
    out = _tools()["get_market_index_info"]()
    assert "【20260930 證交所指數收盤行情（major）】" in out
    assert "發行量加權股價指數: 26,000.50" in out
    assert "+120.30 (0.46%)" in out
    # category="major" keeps only the weighted index, excluding sector / return indexes
    assert "半導體類指數" not in out
    assert "臺灣生技報酬指數" not in out
