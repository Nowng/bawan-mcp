"""Contract tests for the TAIFEX futures/options split tool (node ``bawan.derivatives.futures-position``).

Offline: registration is inspected through a real ``ToolRegistrar`` over ``FastMCP``
(``RegisteredTools`` collects names/tags); the tool is driven against a stub client that records
``fetch_bytes`` calls and returns canned cp950 CSV, exercising the real source gateway
(``bawan.sources.taifex.institutional.institutional_split``) and the real ``fetch_period``.
Verifies the faithful port of ``TWSEMCPServer/tools/taifex/futures_position.py``.
"""

import asyncio
from datetime import date

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.derivatives.taifex import futures_position
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.taifex.helpers import TAIFEX_CACHE_TTL, TAIFEX_HEADERS
from bawan.sources.taifex.institutional import (
    FUT_AND_OPT_DATE_DOWN_URL,
    long_short_fields,
)

TOOL_NAMES = {"get_futures_institutional"}

# futAndOptDateDown: 日期,身份別 + 期貨 12 figures (千元) + 選擇權 12 figures (千元).
SPLIT_HEADER = "日期,身份別," + ",".join(
    long_short_fields("千元", "期貨") + long_short_fields("千元", "選擇權"))
SPLIT_ROW = ("2025/01/03,外資及陸資,"
             "5142,191988.7,27454,1092168.0,-22312,-900179.3,183324,6101301.5,146420,5462769.7,36904,638531.8,"
             "27454,923456.1,21130,709876.5,6324,213579.6,92077,2815204.9,77127,2382367.9,14950,432837.0")
CSV = SPLIT_HEADER + "\n" + SPLIT_ROW + "\n"
HTML_NO_DATA = b"<!DOCTYPE HTML><html>DateTime error</html>"


class _StubClient:
    """Records every ``fetch_bytes`` call and returns one canned cp950 body."""

    def __init__(self, csv_text=CSV):
        self._body = csv_text.encode("cp950") if isinstance(csv_text, str) else csv_text
        self.calls = []

    def fetch_bytes(self, url, data=None, **kwargs):
        self.calls.append({"url": url, "data": data,
                           "method": kwargs.get("method"), "headers": kwargs.get("headers"),
                           "cache_ttl": kwargs.get("cache_ttl")})
        return self._body


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"taifex"}), registered=registered)
    futures_position.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


# --- registration ---


def test_registers_exactly_one_tool():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"taifex"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- wiring ---


def test_posts_the_fut_and_opt_download_page():
    client = _StubClient()
    mcp, _ = _register(client)
    _fn(mcp, "get_futures_institutional")(start_date="20250103", end_date="20250103")
    assert client.calls == [{
        "url": FUT_AND_OPT_DATE_DOWN_URL,
        "data": {"queryStartDate": "2025/01/03", "queryEndDate": "2025/01/03"},
        "method": "POST",
        "headers": TAIFEX_HEADERS,
        "cache_ttl": TAIFEX_CACHE_TTL,
    }]


# --- rendering ---


def test_renders_futures_and_options_side_by_side():
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_futures_institutional")(start_date="20250103", end_date="20250103") == (
        "【三大法人期貨/選擇權分計】20250103（共 1 筆）\n"
        "\n"
        "2025/01/03 | 外資及陸資\n"
        "  期貨: 交易 多5142/空27454/淨-22312（淨額 -900179.3 千元）| "
        "未平倉 多183324/空146420/淨36904（淨額 638531.8 千元）\n"
        "  選擇權: 交易 多27454/空21130/淨6324（淨額 213579.6 千元）| "
        "未平倉 多92077/空77127/淨14950（淨額 432837.0 千元）"
    )


def test_row_cap_notes_the_dropped_rows():
    # 301 rows, over the 300 cap: 28 February days plus 273 identical March rows.
    rows = [SPLIT_ROW.replace("2025/01/03", f"2025/02/{d:02d}") for d in range(1, 29)]
    rows += [SPLIT_ROW.replace("2025/01/03", "2025/03/03")] * 273  # 301 total
    mcp, _ = _register(_StubClient(SPLIT_HEADER + "\n" + "\n".join(rows) + "\n"))
    out = _fn(mcp, "get_futures_institutional")(start_date="20250101", end_date="20250331")
    assert out.startswith("【三大法人期貨/選擇權分計】20250101～20250331（共 301 筆，"
                          "僅顯示前 300 筆（請縮小 start_date～end_date））\n")
    assert "2025/03/03" in out


# --- latest day ---


def test_default_queries_the_latest_trading_day(monkeypatch):
    monkeypatch.setattr("bawan.sources.taifex.helpers.taipei_today", lambda: date(2025, 1, 6))
    client = _StubClient()
    mcp, _ = _register(client)
    out = _fn(mcp, "get_futures_institutional")()
    assert out.startswith("【三大法人期貨/選擇權分計】20250106（最新交易日）（共 1 筆）\n")
    assert client.calls[0]["data"] == {"queryStartDate": "2025/01/06", "queryEndDate": "2025/01/06"}


# --- error paths ---


def test_span_over_92_days_is_rejected():
    mcp, _ = _register(_StubClient())
    with pytest.raises(ToolError, match="查詢區間不可超過 92 天（收到 365 天），請縮小 start_date～end_date 範圍後重試"):
        _fn(mcp, "get_futures_institutional")(start_date="20240101", end_date="20241231")


def test_start_after_end_is_rejected():
    mcp, _ = _register(_StubClient())
    with pytest.raises(ToolError, match="起始日期 20250103 不可晚於結束日期 20250101"):
        _fn(mcp, "get_futures_institutional")(start_date="20250103", end_date="20250101")


def test_no_data_has_its_own_message():
    mcp, _ = _register(_StubClient(HTML_NO_DATA))
    assert _fn(mcp, "get_futures_institutional")(start_date="20250103", end_date="20250103") == (
        "查無 20250103 的三大法人期貨/選擇權分計資料，日期區間可能超出資料保存範圍（約近 3 年內）")


def test_module_constants():
    assert futures_position.MAX_SPAN_DAYS == 92
    assert futures_position.MAX_OUTPUT_ROWS == 300
