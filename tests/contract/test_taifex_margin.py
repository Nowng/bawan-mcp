"""Contract tests for the TAIFEX margin tools (bawan.derivatives.taifex.margin).

Pins the reference behaviour of TWSEMCPServer/tools/taifex/margin.py: the openapi URLs,
the TAIFEX headers, the exact rendered strings, and the 查無 / filter messages.
"""

import asyncio

from fastmcp import FastMCP

from bawan.derivatives.taifex import margin
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.taifex.helpers import TAIFEX_HEADERS

TOOL_NAMES = {"get_index_futures_margin", "get_stock_futures_margin"}


class _StubClient:
    """Records fetch_json calls; replies from a queue of canned bodies."""

    def __init__(self, *bodies):
        self._bodies = list(bodies)
        self.calls = []

    def fetch_json(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return self._bodies.pop(0)


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"taifex"}), registered=registered)
    margin.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def test_registers_both_tools_with_the_taifex_tag():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"taifex"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- index futures / options margin ---


def test_index_margin_requests_the_openapi_url_with_taifex_headers():
    client = _StubClient([])
    mcp, _ = _register(client)
    _fn(mcp, "get_index_futures_margin")()
    assert len(client.calls) == 1
    url, kwargs = client.calls[0]
    assert url == margin._INDEX_MARGIN_URL
    assert kwargs == {"headers": TAIFEX_HEADERS}


def test_index_margin_renders_the_three_margin_amounts():
    row = {"Date": "2026-12-12", "Contract": "臺股期貨", "ClearingMargin": "123456",
           "MaintenanceMargin": "98765", "InitialMargin": "162111"}
    mcp, _ = _register(_StubClient([row]))
    assert _fn(mcp, "get_index_futures_margin")() == (
        "【股價指數類保證金一覽】2026-12-12\n"
        "\n"
        "▶ 臺股期貨\n"
        "  結算保證金: 123456 元\n"
        "  維持保證金: 98765 元\n"
        "  原始保證金: 162111 元"
    )


def test_index_margin_empty_and_non_list_replies_share_one_message():
    for body in ([], {"unexpected": "shape"}, None):
        mcp, _ = _register(_StubClient(body))
        assert _fn(mcp, "get_index_futures_margin")() == "查無股價指數類保證金資料"


def test_index_margin_contract_filter_is_a_substring_match():
    rows = [
        {"Date": "2026-12-12", "Contract": "臺股期貨", "ClearingMargin": "1", "MaintenanceMargin": "2", "InitialMargin": "3"},
        {"Date": "2026-12-12", "Contract": "電子期貨", "ClearingMargin": "4", "MaintenanceMargin": "5", "InitialMargin": "6"},
    ]
    mcp, _ = _register(_StubClient(rows))
    out = _fn(mcp, "get_index_futures_margin")(contract="臺股")
    assert out.startswith("【股價指數類保證金一覽】2026-12-12\n")
    assert "臺股期貨" in out and "電子期貨" not in out


def test_index_margin_unknown_contract_lists_available_names_sorted():
    rows = [{"Date": "2026-12-12", "Contract": "電子期貨"}, {"Date": "2026-12-12", "Contract": "臺股期貨"}]
    mcp, _ = _register(_StubClient(rows))
    assert _fn(mcp, "get_index_futures_margin")(contract="金融") == (
        "查無「金融」。可用商品：\n臺股期貨\n電子期貨"
    )


# --- stock futures margin ---


def test_stock_margin_requests_the_openapi_url_with_taifex_headers():
    client = _StubClient([])
    mcp, _ = _register(client)
    _fn(mcp, "get_stock_futures_margin")()
    assert client.calls[0][0] == margin._STOCK_MARGIN_URL
    assert client.calls[0][1] == {"headers": TAIFEX_HEADERS}


def test_stock_margin_renders_group_and_margin_rates():
    row = {"Date": "2026-12-12", "Contract": "CDF", "UnderlyingSecurityCode": "2330",
           "ContractName": "台積電", "GroupLevel": "第一組",
           "ClearingMarginRate": "13.5%", "MaintenanceMarginRate": "10.5%", "InitialMarginRate": "16.5%"}
    mcp, _ = _register(_StubClient([row]))
    assert _fn(mcp, "get_stock_futures_margin")() == (
        "【股票期貨保證金一覽】2026-12-12（共 1 筆）\n"
        "\n"
        "▶ CDF（2330 台積電）第一組\n"
        "  結算保證金率: 13.5%  維持: 10.5%  原始: 16.5%"
    )


def test_stock_margin_empty_reply_has_its_own_message():
    mcp, _ = _register(_StubClient([]))
    assert _fn(mcp, "get_stock_futures_margin")() == "查無股票期貨保證金資料"


def test_stock_margin_filters_by_security_code_or_contract_code():
    rows = [
        {"Date": "2026-12-12", "Contract": "CDF", "UnderlyingSecurityCode": "2330", "ContractName": "台積電", "GroupLevel": "第一組"},
        {"Date": "2026-12-12", "Contract": "QFF", "UnderlyingSecurityCode": "2330", "ContractName": "台積電", "GroupLevel": "第二組"},
        {"Date": "2026-12-12", "Contract": "TXF", "UnderlyingSecurityCode": "2318", "ContractName": "ADP", "GroupLevel": "第三組"},
    ]
    mcp, _ = _register(_StubClient(rows, rows))
    out = _fn(mcp, "get_stock_futures_margin")(stock_code="2330")
    assert "（共 2 筆）" in out and "CDF" in out and "QFF" in out and "TXF" not in out
    out = _fn(mcp, "get_stock_futures_margin")(stock_code="txf")
    assert "（共 1 筆）" in out and "TXF" in out and "CDF" not in out


def test_stock_margin_unknown_code_has_its_own_message():
    mcp, _ = _register(_StubClient([{"Date": "2026-12-12", "Contract": "CDF", "UnderlyingSecurityCode": "2330"}]))
    assert _fn(mcp, "get_stock_futures_margin")(stock_code="9999") == (
        "查無股票代號或契約代碼「9999」的股票期貨保證金資料"
    )
