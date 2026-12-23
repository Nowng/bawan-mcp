"""Contract tests for the TAIFEX Put/Call Ratio tool (node ``bawan.derivatives.put-call-ratio``).

Offline: registration is inspected through a real ``ToolRegistrar`` over ``FastMCP``
(``RegisteredTools`` collects names/tags); the tool is driven against a stub client that records
``fetch_bytes`` calls and returns canned cp950 CSV, exercising the real source gateway
(``bawan.sources.taifex.put_call_ratio.put_call_ratios``). Verifies the faithful port of
``TWSEMCPServer/tools/taifex/put_call_ratio.py``.
"""

import asyncio
from datetime import date

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.derivatives.taifex import put_call_ratio
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.taifex.helpers import TAIFEX_CACHE_TTL, TAIFEX_HEADERS
from bawan.sources.taifex.put_call_ratio import FIELDS, PC_RATIO_DOWN_URL

TOOL_NAMES = {"get_put_call_ratio"}

# pcRatioDown: 7 columns; published rows are one empty cell wider than the header.
PCR_HEADER = ",".join(FIELDS)
PCR_ROW = "2025/01/04,409683,362995,112.86,291020,209950,138.61,"
CSV = PCR_HEADER + "\n" + PCR_ROW + "\n"
HTML_NO_DATA = b"<!DOCTYPE HTML><html>DateTime error</html>"

RENDERED_ROW = ("2025/01/04 | 成交量 PCR:112.86%（Put:409683 Call:362995） | "
                "未平倉 PCR:138.61%（Put:291020 Call:209950）")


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
    put_call_ratio.register_tools(registrar, client=client)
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


def test_posts_the_pc_ratio_download_page():
    client = _StubClient()
    mcp, _ = _register(client)
    _fn(mcp, "get_put_call_ratio")(start_date="20250104", end_date="20250104")
    assert client.calls == [{
        "url": PC_RATIO_DOWN_URL,
        "data": {"queryStartDate": "2025/01/04", "queryEndDate": "2025/01/04"},
        "method": "POST",
        "headers": TAIFEX_HEADERS,
        "cache_ttl": TAIFEX_CACHE_TTL,
    }]


# --- rendering ---


def test_renders_a_single_day():
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_put_call_ratio")(start_date="20250104", end_date="20250104") == (
        "【台指選擇權 Put/Call Ratio】20250104～20250104（共 1 個交易日）\n"
        "\n"
        + RENDERED_ROW)


def test_start_only_defaults_the_end_to_the_same_day():
    client = _StubClient()
    mcp, _ = _register(client)
    out = _fn(mcp, "get_put_call_ratio")(start_date="20250104")
    assert out.startswith("【台指選擇權 Put/Call Ratio】20250104～20250104（共 1 個交易日）\n")
    assert client.calls[0]["data"] == {"queryStartDate": "2025/01/04", "queryEndDate": "2025/01/04"}


def test_default_queries_the_recent_30_day_window(monkeypatch):
    monkeypatch.setattr("bawan.derivatives.taifex.put_call_ratio.taipei_today", lambda: date(2025, 1, 6))
    client = _StubClient()
    mcp, _ = _register(client)
    out = _fn(mcp, "get_put_call_ratio")()
    assert out == (
        "【台指選擇權 Put/Call Ratio】近 30 天（共 1 個交易日）\n"
        "\n"
        + RENDERED_ROW)
    assert client.calls[0]["data"] == {"queryStartDate": "2024/12/07", "queryEndDate": "2025/01/06"}


# --- error paths ---


def test_span_over_30_days_is_rejected():
    mcp, _ = _register(_StubClient())
    with pytest.raises(ToolError, match="查詢區間不可超過 30 天（收到 59 天），請縮小 start_date～end_date 範圍後重試"):
        _fn(mcp, "get_put_call_ratio")(start_date="20250101", end_date="20250301")


def test_start_after_end_is_rejected():
    mcp, _ = _register(_StubClient())
    with pytest.raises(ToolError, match="起始日期 20250105 不可晚於結束日期 20250103"):
        _fn(mcp, "get_put_call_ratio")(start_date="20250105", end_date="20250103")


def test_no_data_has_its_own_message():
    mcp, _ = _register(_StubClient(HTML_NO_DATA))
    assert _fn(mcp, "get_put_call_ratio")(start_date="20250104", end_date="20250104") == (
        "查無 20250104～20250104 的 Put/Call Ratio 資料，日期區間可能無效或超出範圍")


def test_module_constants():
    assert put_call_ratio.MAX_SPAN_DAYS == 30
