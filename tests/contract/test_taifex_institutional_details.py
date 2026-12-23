"""Contract tests for the TAIFEX institutional by-contract detail tools (node ``bawan.derivatives.institutional-details``).

Offline: registration is inspected through a real ``ToolRegistrar`` over ``FastMCP``
(``RegisteredTools`` collects names/tags); the tools are driven against a stub client that records
``fetch_bytes`` calls and returns canned cp950 CSV, exercising the real source gateways
(``bawan.sources.taifex.institutional``) and the real ``fetch_period``. Verifies the faithful port
of ``TWSEMCPServer/tools/taifex/institutional_details.py``.
"""

import asyncio

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.derivatives.taifex import institutional_details
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.taifex.helpers import TAIFEX_CACHE_TTL, TAIFEX_HEADERS
from bawan.sources.taifex.institutional import (
    BUY_SELL_FIELDS,
    CALLS_AND_PUTS_DATE_DOWN_URL,
    FUT_CONTRACTS_DATE_DOWN_URL,
    OPT_CONTRACTS_DATE_DOWN_URL,
    long_short_fields,
)

TOOL_NAMES = {"get_institutional_traders_by_futures", "get_institutional_traders_by_options",
              "get_institutional_traders_calls_puts"}

# futContractsDateDown / optContractsDateDown: 日期,商品名稱,身份別 + 12 figures (千元).
CONTRACT_HEADER = "日期,商品名稱,身份別," + ",".join(long_short_fields("千元"))
FUTURES_ROW = ("2025/01/03,臺股期貨,自營商,"
               "27454,1092168.0,32596,1284156.7,-5142,-191988.7,"
               "183324,6101301.5,146420,5462769.7,36904,638531.8")
ELECTRONICS_ROW = FUTURES_ROW.replace("臺股期貨", "電子期貨").replace("自營商", "投信")
OPT_ROW = FUTURES_ROW.replace("臺股期貨", "臺指選擇權")
CSV = CONTRACT_HEADER + "\n" + FUTURES_ROW + "\n"

# callsAndPutsDateDown: 日期,商品名稱,買賣權別,身份別 + 12 figures (千元), 買方/賣方 sides.
CALLS_HEADER = "日期,商品名稱,買賣權別,身份別," + ",".join(BUY_SELL_FIELDS)
CALL_ROW = ("2025/01/03,臺指選擇權,CALL,外資及陸資,"
            "27454,923456.1,21130,709876.5,6324,213579.6,"
            "92077,2815204.9,77127,2382367.9,14950,432837.0")
PUT_ROW = ("2025/01/03,臺指選擇權,PUT,外資及陸資,"
           "1111,2222.0,3333,4444.0,-2222,-2222.0,"
           "5555,6666.0,7777,8888.0,-2222,-2222.0")
CALLS_CSV = CALLS_HEADER + "\n" + CALL_ROW + "\n" + PUT_ROW + "\n"
CALL_ONLY_CSV = CALLS_HEADER + "\n" + CALL_ROW + "\n"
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
    institutional_details.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


# --- registration ---


def test_registers_exactly_three_tools():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"taifex"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- wiring ---


def test_each_tool_posts_its_own_download_page():
    client = _StubClient(by_url={CALLS_AND_PUTS_DATE_DOWN_URL: CALLS_CSV})
    mcp, _ = _register(client)
    _fn(mcp, "get_institutional_traders_by_futures")(start_date="20250103", end_date="20250103")
    _fn(mcp, "get_institutional_traders_by_options")(start_date="20250103", end_date="20250103")
    _fn(mcp, "get_institutional_traders_calls_puts")(start_date="20250103", end_date="20250103")
    urls = [c["url"] for c in client.calls]
    datas = [c["data"] for c in client.calls]
    assert urls == [FUT_CONTRACTS_DATE_DOWN_URL, OPT_CONTRACTS_DATE_DOWN_URL, CALLS_AND_PUTS_DATE_DOWN_URL]
    assert datas == [{"queryStartDate": "2025/01/03", "queryEndDate": "2025/01/03", "commodityId": ""}] * 3
    assert all(c["method"] == "POST" and c["headers"] is TAIFEX_HEADERS
               and c["cache_ttl"] == TAIFEX_CACHE_TTL for c in client.calls)


def test_contract_code_filter_goes_to_the_server():
    client = _StubClient()
    mcp, _ = _register(client)
    _fn(mcp, "get_institutional_traders_by_futures")(contract="TXF", start_date="20250103", end_date="20250103")
    assert client.calls[0]["data"] == {"queryStartDate": "2025/01/03", "queryEndDate": "2025/01/03",
                                       "commodityId": "TXF"}


# --- rendering: futures / options ---


def test_renders_futures_contract_details():
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_institutional_traders_by_futures")(start_date="20250103", end_date="20250103") == (
        "【三大法人期貨契約交易明細】20250103（共 1 筆）\n"
        "\n"
        "▶ 2025/01/03 臺股期貨\n"
        "  自營商\n"
        "    交易量: 多 27454 / 空 32596 / 淨 -5142\n"
        "    交易金額(千元): 多 1092168.0 / 空 1284156.7 / 淨 -191988.7\n"
        "    未平倉口數: 多 183324 / 空 146420 / 淨 36904\n"
        "    未平倉契約價值(千元): 多 6101301.5 / 空 5462769.7 / 淨 638531.8"
    )


def test_renders_options_contract_details():
    mcp, _ = _register(_StubClient(CONTRACT_HEADER + "\n" + OPT_ROW + "\n"))
    assert _fn(mcp, "get_institutional_traders_by_options")(start_date="20250103", end_date="20250103") == (
        "【三大法人選擇權契約交易明細】20250103（共 1 筆）\n"
        "\n"
        "▶ 2025/01/03 臺指選擇權\n"
        "  自營商\n"
        "    交易量: 多 27454 / 空 32596 / 淨 -5142\n"
        "    交易金額(千元): 多 1092168.0 / 空 1284156.7 / 淨 -191988.7\n"
        "    未平倉口數: 多 183324 / 空 146420 / 淨 36904\n"
        "    未平倉契約價值(千元): 多 6101301.5 / 空 5462769.7 / 淨 638531.8"
    )


# --- rendering: calls / puts ---


def test_renders_calls_and_puts_separately():
    mcp, _ = _register(_StubClient(CALLS_CSV))
    assert _fn(mcp, "get_institutional_traders_calls_puts")(start_date="20250103", end_date="20250103") == (
        "【三大法人選擇權買賣權分計】20250103（共 2 筆）\n"
        "\n"
        "▶ 2025/01/03 臺指選擇權 CALL\n"
        "  外資及陸資\n"
        "    交易量: 買方 27454 / 賣方 21130 / 淨 6324\n"
        "    交易金額(千元): 買方 923456.1 / 賣方 709876.5 / 淨 213579.6\n"
        "    未平倉口數: 買方 92077 / 賣方 77127 / 淨 14950\n"
        "    未平倉契約價值(千元): 買方 2815204.9 / 賣方 2382367.9 / 淨 432837.0\n"
        "▶ 2025/01/03 臺指選擇權 PUT\n"
        "  外資及陸資\n"
        "    交易量: 買方 1111 / 賣方 3333 / 淨 -2222\n"
        "    交易金額(千元): 買方 2222.0 / 賣方 4444.0 / 淨 -2222.0\n"
        "    未平倉口數: 買方 5555 / 賣方 7777 / 淨 -2222\n"
        "    未平倉契約價值(千元): 買方 6666.0 / 賣方 8888.0 / 淨 -2222.0"
    )


def test_call_put_filter_keeps_only_that_side():
    mcp, _ = _register(_StubClient(CALLS_CSV))
    out = _fn(mcp, "get_institutional_traders_calls_puts")(call_put="call", start_date="20250103", end_date="20250103")
    assert out.startswith("【三大法人選擇權買賣權分計】20250103（共 1 筆）\n")
    assert "▶ 2025/01/03 臺指選擇權 CALL" in out
    assert "PUT" not in out


def test_call_put_filter_without_a_match_says_so():
    mcp, _ = _register(_StubClient(CALL_ONLY_CSV))
    assert _fn(mcp, "get_institutional_traders_calls_puts")(call_put="PUT", start_date="20250103", end_date="20250103") == (
        "查無 全部契約 在 20250103 的 PUT 資料")


# --- contract name filters ---


def test_chinese_contract_name_filters_locally():
    mcp, _ = _register(_StubClient(CONTRACT_HEADER + "\n" + FUTURES_ROW + "\n" + ELECTRONICS_ROW + "\n"))
    out = _fn(mcp, "get_institutional_traders_by_futures")(contract="電子", start_date="20250103", end_date="20250103")
    assert out.startswith("【三大法人期貨契約交易明細】20250103（共 1 筆）\n")
    assert "▶ 2025/01/03 電子期貨" in out
    assert "臺股期貨" not in out


def test_unknown_contract_name_lists_the_available_ones():
    mcp, _ = _register(_StubClient(CONTRACT_HEADER + "\n" + FUTURES_ROW + "\n" + ELECTRONICS_ROW + "\n"))
    assert _fn(mcp, "get_institutional_traders_by_futures")(contract="摩根", start_date="20250103", end_date="20250103") == (
        "查無契約「摩根」。20250103 可用契約：臺股期貨、電子期貨")


# --- error paths ---


@pytest.mark.parametrize("tool, message", [
    ("get_institutional_traders_by_futures",
     "查無 全部契約 在 20250103 的三大法人期貨資料，請確認契約代碼；日期也可能超出保存範圍（約近 3 年內）"),
    ("get_institutional_traders_by_options",
     "查無 全部契約 在 20250103 的三大法人選擇權資料，請確認契約代碼；日期也可能超出保存範圍（約近 3 年內）"),
    ("get_institutional_traders_calls_puts",
     "查無 全部契約 在 20250103 的三大法人買賣權分計資料，請確認契約代碼；日期也可能超出保存範圍（約近 3 年內）"),
])
def test_no_data_has_its_own_message(tool, message):
    mcp, _ = _register(_StubClient(HTML_NO_DATA))
    assert _fn(mcp, tool)(start_date="20250103", end_date="20250103") == message


def test_span_over_92_days_is_rejected():
    mcp, _ = _register(_StubClient())
    with pytest.raises(ToolError, match="查詢區間不可超過 92 天（收到 365 天），請縮小 start_date～end_date 範圍後重試"):
        _fn(mcp, "get_institutional_traders_by_futures")(start_date="20240101", end_date="20241231")


def test_module_constants():
    assert institutional_details.MAX_SPAN_DAYS == 92
    assert institutional_details.MAX_OUTPUT_ROWS == 300
