"""Contract tests for the TAIFEX institutional combined-totals tool (node ``bawan.derivatives.institutional-general``).

Offline: registration is inspected through a real ``ToolRegistrar`` over ``FastMCP``
(``RegisteredTools`` collects names/tags); the tool is driven against a stub client that records
``fetch_bytes`` calls and returns canned cp950 CSV, exercising the real source gateway
(``bawan.sources.taifex.institutional.institutional_totals``) and the real ``fetch_period``.
Verifies the faithful port of ``TWSEMCPServer/tools/taifex/institutional_general.py``.
"""

import asyncio
from datetime import date

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.derivatives.taifex import institutional_general
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.taifex.helpers import TAIFEX_CACHE_TTL, TAIFEX_HEADERS
from bawan.sources.taifex.institutional import (
    TOTAL_TABLE_DATE_DOWN_URL,
    long_short_fields,
)

TOOL_NAMES = {"get_institutional_general"}

# totalTableDateDown: 日期,身份別 + 12 figures (百萬元).
TOTAL_HEADER = "日期,身份別," + ",".join(long_short_fields("百萬元"))
TOTAL_ROW = ("2025/01/03,外資及陸資,"
             "32596,1284156.7,27454,1092168.0,5142,191988.7,"
             "183324,6101301.5,146420,5462769.7,36904,638531.8")
CSV = TOTAL_HEADER + "\n" + TOTAL_ROW + "\n"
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
    institutional_general.register_tools(registrar, client=client)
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


def test_posts_the_total_table_download_page():
    client = _StubClient()
    mcp, _ = _register(client)
    _fn(mcp, "get_institutional_general")(start_date="20250103", end_date="20250103")
    assert client.calls == [{
        "url": TOTAL_TABLE_DATE_DOWN_URL,
        "data": {"queryStartDate": "2025/01/03", "queryEndDate": "2025/01/03"},
        "method": "POST",
        "headers": TAIFEX_HEADERS,
        "cache_ttl": TAIFEX_CACHE_TTL,
    }]


# --- rendering ---


def test_renders_the_combined_totals():
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_institutional_general")(start_date="20250103", end_date="20250103") == (
        "【三大法人整體交易總表（期貨+選擇權）】20250103（共 1 筆）\n"
        "\n"
        "2025/01/03 | 外資及陸資\n"
        "  交易量: 多 32596 / 空 27454 / 淨 5142\n"
        "  交易金額(百萬): 多 1284156.7 / 空 1092168.0 / 淨 191988.7\n"
        "  未平倉口數: 多 183324 / 空 146420 / 淨 36904\n"
        "  未平倉契約價值(百萬): 多 6101301.5 / 空 5462769.7 / 淨 638531.8"
    )


def test_row_cap_notes_the_dropped_rows():
    # 301 rows, over the 300 cap: 28 February days plus 273 identical March rows.
    rows = [TOTAL_ROW.replace("2025/01/03", f"2025/02/{d:02d}") for d in range(1, 29)]
    rows += [TOTAL_ROW.replace("2025/01/03", "2025/03/03")] * 273  # 301 total
    mcp, _ = _register(_StubClient(TOTAL_HEADER + "\n" + "\n".join(rows) + "\n"))
    out = _fn(mcp, "get_institutional_general")(start_date="20250101", end_date="20250331")
    assert out.startswith("【三大法人整體交易總表（期貨+選擇權）】20250101～20250331（共 301 筆，"
                          "僅顯示前 300 筆（請縮小 start_date～end_date））\n")
    assert "2025/03/03" in out


# --- latest day ---


def test_default_queries_the_latest_trading_day(monkeypatch):
    monkeypatch.setattr("bawan.sources.taifex.helpers.taipei_today", lambda: date(2025, 1, 6))
    client = _StubClient(TOTAL_HEADER + "\n" + TOTAL_ROW.replace("2025/01/03", "2025/01/06") + "\n")
    mcp, _ = _register(client)
    out = _fn(mcp, "get_institutional_general")()
    assert out.startswith("【三大法人整體交易總表（期貨+選擇權）】20250106（最新交易日）（共 1 筆）\n")
    assert "2025/01/06 | 外資及陸資" in out
    assert client.calls[0]["data"] == {"queryStartDate": "2025/01/06", "queryEndDate": "2025/01/06"}


# --- error paths ---


def test_span_over_92_days_is_rejected():
    mcp, _ = _register(_StubClient())
    with pytest.raises(ToolError, match="查詢區間不可超過 92 天（收到 365 天），請縮小 start_date～end_date 範圍後重試"):
        _fn(mcp, "get_institutional_general")(start_date="20240101", end_date="20241231")


def test_start_after_end_is_rejected():
    mcp, _ = _register(_StubClient())
    with pytest.raises(ToolError, match="起始日期 20250103 不可晚於結束日期 20250101"):
        _fn(mcp, "get_institutional_general")(start_date="20250103", end_date="20250101")


def test_no_data_has_its_own_message():
    mcp, _ = _register(_StubClient(HTML_NO_DATA))
    assert _fn(mcp, "get_institutional_general")(start_date="20250103", end_date="20250103") == (
        "查無 20250103 的三大法人期貨+選擇權總表資料，日期區間可能超出資料保存範圍（約近 3 年內）")


def test_module_constants():
    assert institutional_general.MAX_SPAN_DAYS == 92
    assert institutional_general.MAX_OUTPUT_ROWS == 300
