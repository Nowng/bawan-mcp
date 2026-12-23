"""Contract tests for the TAIFEX large-traders open-interest tools (node ``bawan.derivatives.large-traders-oi``).

Offline: registration is inspected through a real ``ToolRegistrar`` over ``FastMCP``
(``RegisteredTools`` collects names/tags); the tools are driven against a stub client that records
``fetch_bytes`` calls and returns canned cp950 CSV, exercising the real source gateways
(``bawan.sources.taifex.large_traders``) and the real ``fetch_period``. Verifies the faithful port
of ``TWSEMCPServer/tools/taifex/large_traders_oi.py``.
"""

import asyncio

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.derivatives.taifex import large_traders_oi
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.taifex.helpers import TAIFEX_CACHE_TTL, TAIFEX_HEADERS
from bawan.sources.taifex.large_traders import (
    FIELDS,
    LARGE_TRADER_FUT_DOWN_URL,
    LARGE_TRADER_OPT_DOWN_URL,
)

TOOL_NAMES = {"get_large_traders_futures_oi", "get_large_traders_options_oi"}

FUT_HEADER = ",".join(FIELDS)
FUT_ROWS = [
    "2025/01/03,TX,臺股期貨(TX+MTX/4+TMF/20),202501,0,12345,23456,34567,45678,500000",
    "2025/01/03,TX,臺股期貨(TX+MTX/4+TMF/20),999999,1,8888,7777,6666,5555,500000",
    "2025/01/03,MXF,小型臺指期貨(MXF),202501,0,100,200,300,400,9999",
]
CSV = FUT_HEADER + "\n" + "\n".join(FUT_ROWS) + "\n"

OPT_HEADER = ",".join(FIELDS + ("買賣權",))
OPT_ROWS = [
    "2025/01/03,TXO,臺指選擇權(TXO),202501,0,111,222,333,444,50000,買權",
    "2025/01/03,TXO,臺指選擇權(TXO),202501,0,555,666,777,888,50000,賣權",
]
OPT_CSV = OPT_HEADER + "\n" + "\n".join(OPT_ROWS) + "\n"
CALL_ONLY_OPT_CSV = OPT_HEADER + "\n" + OPT_ROWS[0] + "\n"
HTML_NO_DATA = b"<!DOCTYPE HTML><html>DateTime error</html>"


class _StubClient:
    """Records every ``fetch_bytes`` call; returns a canned cp950 body (per URL, else the default)."""

    def __init__(self, csv_text=CSV, by_url=None):
        self._default = csv_text.encode("cp950") if isinstance(csv_text, str) else csv_text
        self._by_url = {u: (t.encode("cp950") if isinstance(t, str) else t) for u, t in (by_url or {}).items()}
        self.calls = []

    def fetch_bytes(self, url, data=None, **kwargs):
        self.calls.append({"url": url, "data": data,
                           "method": kwargs.get("method"), "headers": kwargs.get("headers"),
                           "cache_ttl": kwargs.get("cache_ttl")})
        return self._by_url.get(url, self._default)


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"taifex"}), registered=registered)
    large_traders_oi.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


# --- registration ---


def test_registers_exactly_two_tools():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"taifex"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- wiring (no contract filter exists on either page) ---


def test_each_tool_posts_its_own_download_page():
    client = _StubClient(by_url={LARGE_TRADER_OPT_DOWN_URL: OPT_CSV})
    mcp, _ = _register(client)
    _fn(mcp, "get_large_traders_futures_oi")(start_date="20250103", end_date="20250103")
    _fn(mcp, "get_large_traders_options_oi")(start_date="20250103", end_date="20250103")
    assert [c["url"] for c in client.calls] == [LARGE_TRADER_FUT_DOWN_URL, LARGE_TRADER_OPT_DOWN_URL]
    assert [c["data"] for c in client.calls] == [
        {"queryStartDate": "2025/01/03", "queryEndDate": "2025/01/03"}] * 2
    assert all(c["method"] == "POST" and c["headers"] is TAIFEX_HEADERS
               and c["cache_ttl"] == TAIFEX_CACHE_TTL for c in client.calls)


# --- futures rendering ---


def test_renders_futures_positions():
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_large_traders_futures_oi")(start_date="20250103", end_date="20250103") == (
        "【期貨大額交易人未沖銷部位】TX（臺股期貨(TX+MTX/4+TMF/20)）| 20250103（共 2 筆）\n"
        "\n"
        "2025/01/03 | 到期月 202501 | 所有交易人 | "
        "前五大: 多 12345 / 空 23456 | 前十大: 多 34567 / 空 45678 | 市場總未平倉: 500000\n"
        "2025/01/03 | 所有月份總計 | 特定法人 | "
        "前五大: 多 8888 / 空 7777 | 前十大: 多 6666 / 空 5555 | 市場總未平倉: 500000"
    )


def test_blank_contract_lists_available_codes():
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_large_traders_futures_oi")(contract="", start_date="20250103", end_date="20250103") == (
        "20250103 可用期貨契約代碼（共 2 種）：\n"
        "MXF(小型臺指期貨(MXF))、TX(臺股期貨(TX+MTX/4+TMF/20))")


def test_unknown_contract_says_not_found():
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_large_traders_futures_oi")(contract="XXX", start_date="20250103", end_date="20250103") == (
        "查無契約 XXX 在 20250103 的大額交易人資料（留空 contract 可列出可用代碼）")


def test_futures_no_data_has_its_own_message():
    mcp, _ = _register(_StubClient(HTML_NO_DATA))
    assert _fn(mcp, "get_large_traders_futures_oi")(start_date="20250103", end_date="20250103") == (
        "查無 20250103 的期貨大額交易人未沖銷部位資料")


# --- options rendering ---


def test_renders_options_positions():
    mcp, _ = _register(_StubClient(OPT_CSV))
    assert _fn(mcp, "get_large_traders_options_oi")(start_date="20250103", end_date="20250103") == (
        "【選擇權大額交易人未沖銷部位】TXO（臺指選擇權(TXO)）| 20250103（共 2 筆）\n"
        "\n"
        "2025/01/03 | 買權 | 到期月 202501 | 所有交易人 | "
        "前五大: 多 111 / 空 222 | 前十大: 多 333 / 空 444 | 市場總未平倉: 50000\n"
        "2025/01/03 | 賣權 | 到期月 202501 | 所有交易人 | "
        "前五大: 多 555 / 空 666 | 前十大: 多 777 / 空 888 | 市場總未平倉: 50000"
    )


def test_call_put_filter_keeps_only_that_side():
    mcp, _ = _register(_StubClient(OPT_CSV))
    out = _fn(mcp, "get_large_traders_options_oi")(call_put="買權", start_date="20250103", end_date="20250103")
    assert out.startswith("【選擇權大額交易人未沖銷部位】TXO（臺指選擇權(TXO)）| 20250103（共 1 筆）\n")
    assert "| 買權 |" in out
    assert "賣權" not in out


def test_call_put_filter_without_a_match_says_so():
    mcp, _ = _register(_StubClient(CALL_ONLY_OPT_CSV))
    assert _fn(mcp, "get_large_traders_options_oi")(call_put="賣權", start_date="20250103", end_date="20250103") == (
        "查無契約 TXO 在 20250103 的賣權大額交易人資料")


def test_options_blank_contract_lists_available_codes():
    mcp, _ = _register(_StubClient(OPT_CSV))
    assert _fn(mcp, "get_large_traders_options_oi")(contract="", start_date="20250103", end_date="20250103") == (
        "20250103 可用選擇權契約代碼（共 1 種）：\nTXO(臺指選擇權(TXO))")


def test_options_no_data_has_its_own_message():
    mcp, _ = _register(_StubClient(HTML_NO_DATA))
    assert _fn(mcp, "get_large_traders_options_oi")(start_date="20250103", end_date="20250103") == (
        "查無 20250103 的選擇權大額交易人未沖銷部位資料")


# --- error paths ---


def test_span_over_31_days_is_rejected():
    mcp, _ = _register(_StubClient())
    with pytest.raises(ToolError, match="查詢區間不可超過 31 天（收到 59 天），請縮小 start_date～end_date 範圍後重試"):
        _fn(mcp, "get_large_traders_futures_oi")(start_date="20250101", end_date="20250301")


def test_start_after_end_is_rejected():
    mcp, _ = _register(_StubClient())
    with pytest.raises(ToolError, match="起始日期 20250103 不可晚於結束日期 20250101"):
        _fn(mcp, "get_large_traders_options_oi")(start_date="20250103", end_date="20250101")


def test_module_constants():
    assert large_traders_oi.MAX_SPAN_DAYS == 31
    assert large_traders_oi.MAX_OUTPUT_ROWS == 300
