"""Contract tests for the history group's simple tools (D3 merge, nodes
``bawan.marketdata.stock-daily``, ``bawan.marketdata.stock-daily-avg``,
``bawan.marketdata.taiex-index-history``, ``bawan.marketdata.market-turnover`` and
``bawan.marketdata.bwibbu-valuation``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the render
path runs the registered tool functions against a stub client that replays canned TWSE JSON
(``tests/fixtures/twse/*.json``), reached through a capture registrar that keeps the decorated
functions. The history gateways call ``client.fetch_json(ABSOLUTE_URL, ...)`` and ignore
``base_url``, so ``tests.helpers.scripted_server`` cannot intercept them — the stub client is
the offline seam. Verifies the faithful ports of ``TWSEMCPServer/tools/history/``
``stock_day.py``, ``stock_day_avg.py``, ``taiex_index_history.py``, ``market_turnover.py`` and
``bwibbu_all.py``.
"""

import json
from pathlib import Path

from fastmcp import FastMCP

from bawan.market_data.history import register_tools as register_history_group
from bawan.market_data.history.simple import (
    register_bwibbu_all_tools,
    register_market_turnover_tools,
    register_stock_day_avg_tools,
    register_stock_day_tools,
    register_taiex_index_history_tools,
    register_tools,
)
from bawan.platform.registry import RegisteredTools, ToolRegistrar

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "twse"


def _fixture(name):
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


SIMPLE_TOOLS = {
    "get_stock_history",
    "get_stock_monthly_average",
    "get_taiex_index_history",
    "get_market_turnover_history",
    "get_stock_valuation_ratios",
}

HISTORY_GROUP_TOOLS = SIMPLE_TOOLS | {
    "get_stock_monthly_trading",
    "get_stock_yearly_trading",
    "get_stock_daily_trading",
    "get_exright_results_history",
    "get_market_index_info",
    # P3e: ported into exright_indices.py (TWSEMCPServer/tools/history/
    # exright_day_trading_indices.py:85-133, node bawan.marketdata.exright-day-trading-indices).
    "get_daily_day_trading_targets",
    # P1b: trading-day-aware cached price history (maverick port,
    # nodes bawan.market_data.price-history / price-history-batch).
    "market_data_get_price_history",
    "market_data_get_price_history_batch",
    # rtk A1 port: symbols enumeration over md_stocks ⋈ md_price_bars.
    "market_data_list_symbols",
}


class _StubClient:
    """Offline seam replaying canned TWSE JSON.

    The history gateways call ``client.fetch_json(ABSOLUTE_URL, params=..., cache_ttl=...)`` and
    never touch ``base_url``, so a local ``scripted_server`` cannot intercept them. This stub
    returns the fixture whose URL key is a substring of the requested URL (longest key wins, so
    ``STOCK_DAY_AVG`` is not shadowed by ``STOCK_DAY``).
    """

    def __init__(self, fixtures):
        self._fixtures = fixtures  # url substring -> fixture dict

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


def _simple_client():
    return _StubClient(
        {
            "STOCK_DAY_AVG": _fixture("stock_day_avg"),
            "STOCK_DAY": _fixture("stock_day"),
            "MI_5MINS_HIST": _fixture("mi_5mins_hist"),
            "FMTQIK": _fixture("fmtqik"),
            "BWIBBU_d": _fixture("bwibbu_d"),
        }
    )


def _simple_tools(client):
    registrar = _CaptureRegistrar()
    register_stock_day_tools(registrar, client)
    register_stock_day_avg_tools(registrar, client)
    register_taiex_index_history_tools(registrar, client)
    register_market_turnover_tools(registrar, client)
    register_bwibbu_all_tools(registrar, client)
    assert set(registrar.tools) == SIMPLE_TOOLS
    return registrar.tools


# --- registration (simple module + group wiring) ---


def test_simple_registers_exactly_five():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    register_tools(registrar, client=_StubClient({}))
    assert set(registered.tags) == SIMPLE_TOOLS
    assert all(tags == frozenset({"twse"}) for tags in registered.tags.values())


def test_history_group_registers_all_thirteen():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    register_history_group(registrar, client=_StubClient({}))
    assert set(registered.tags) == HISTORY_GROUP_TOOLS


# --- stock-daily (bawan.marketdata.stock-daily) ---


def test_stock_history_renders_month_rows():
    out = _simple_tools(_simple_client())["get_stock_history"](stock_no="2330", date="20260901")
    assert "115年09月 2330 台積電" in out
    assert "日期: 2026-09-01 | 開: 2395.00" in out
    assert "收: 2440.00 | 漲跌: +35.00" in out
    assert "成交量: 31855287" in out
    # the "--" day keeps the published change (" 0.00" → two spaces after 漲跌:)
    assert "開: --" in out
    assert "漲跌:  0.00" in out


# --- stock-daily-avg (bawan.marketdata.stock-daily-avg) ---


def test_stock_monthly_average_renders_closes_and_average():
    out = _simple_tools(_simple_client())["get_stock_monthly_average"](stock_no="2330")
    assert "114年01月 2330 台積電 日收盤價及月平均收盤價" in out
    assert "日期: 2025-01-02 | 收盤價: 1,065.00" in out
    # the average row prints without thousands separators (plain), the closes with (printed)
    assert "月平均收盤價: 1102.00" in out


# --- taiex-index-history (bawan.marketdata.taiex-index-history) ---


def test_taiex_index_history_renders_ohlc():
    out = _simple_tools(_simple_client())["get_taiex_index_history"]()
    assert "114年01月 發行量加權股價指數歷史資料" in out
    assert "開:22,975.71 高:23,038.08 低:22,713.63 收:22,832.06" in out


# --- market-turnover (bawan.marketdata.market-turnover) ---


def test_market_turnover_renders_index_and_volume():
    out = _simple_tools(_simple_client())["get_market_turnover_history"]()
    assert "114年01月市場成交資訊" in out
    assert "加權指數:22,832.06（-203.04）" in out
    assert "成交量:6,901,476,303" in out


# --- bwibbu-valuation (bawan.marketdata.bwibbu-valuation) ---


def test_stock_valuation_ratios_renders_rows():
    out = _simple_tools(_simple_client())["get_stock_valuation_ratios"]()
    assert "115年09月30日 個股日本益比、殖利率及股價淨值比" in out
    assert "2330 台積電 | 收盤價: 2,480.00 | 本益比: 28.75" in out
    assert "殖利率: 0.89%（股利年度 114）" in out
    # a "-" P/E parses to None and renders as the blank placeholder
    assert "1101 台泥" in out
    assert "本益比: -" in out
