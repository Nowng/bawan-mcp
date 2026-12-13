"""Contract tests for the OTC (TPEx) trading warning / disposal tools (D5, node
``bawan.marketdata.otc-trading-halt``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the tools are
driven against a recording client that returns canned openapi rows. Verifies the faithful port of
``TWSEMCPServer/tools/otc/trading_halt.py``. These tools have no pagination (whole list rendered).
"""

import asyncio

from fastmcp import FastMCP

from bawan.market_data.otc import trading_halt
from bawan.platform.registry import RegisteredTools, ToolRegistrar


TOOL_NAMES = {"get_otc_warning_stocks", "get_otc_disposal_stocks"}
WARNING_URL = "https://www.tpex.org.tw/openapi/v1/tpex_trading_warning_information"
DISPOSAL_URL = "https://www.tpex.org.tw/openapi/v1/tpex_disposal_information"


class _StubClient:
    pass


class _FakeClient:
    def __init__(self, body):
        self._body = body
        self.calls = []

    def fetch_json(self, url, params=None, **kwargs):
        self.calls.append((url, params))
        return self._body


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse", "tpex"}), registered=registered)
    trading_halt.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


# --- registration ---


def test_registers_exactly_two_tools():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"twse", "tpex"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- wiring ---


def test_warning_tool_fetches_the_warning_url():
    client = _FakeClient([])
    mcp, _ = _register(client)
    _fn(mcp, "get_otc_warning_stocks")()
    assert client.calls == [(WARNING_URL, None)]


def test_disposal_tool_fetches_the_disposal_url():
    client = _FakeClient([])
    mcp, _ = _register(client)
    _fn(mcp, "get_otc_disposal_stocks")()
    assert client.calls == [(DISPOSAL_URL, None)]


# --- warning: empty ---


def test_warning_empty_reply_has_its_own_message():
    mcp, _ = _register(_FakeClient([]))
    assert _fn(mcp, "get_otc_warning_stocks")() == "目前無上櫃注意股票資料"


def test_warning_non_list_reply_has_its_own_message():
    mcp, _ = _register(_FakeClient({"unexpected": "shape"}))
    assert _fn(mcp, "get_otc_warning_stocks")() == "目前無上櫃注意股票資料"


# --- warning: render ---


def test_warning_renders_header_and_one_line_per_stock():
    body = [
        {"SecuritiesCompanyCode": "6205", "CompanyName": "巨人", "TradingInformation": "累積最後了結", "ClosePrice": "45.6"},
        {"SecuritiesCompanyCode": "3296", "CompanyName": "勝華", "TradingInformation": "財務報告", "ClosePrice": "8.12"},
    ]
    mcp, _ = _register(_FakeClient(body))
    assert _fn(mcp, "get_otc_warning_stocks")() == (
        "【上櫃注意股票】（共 2 筆）\n"
        "\n"
        "6205 巨人 | 收盤: 45.6 | 注意事由: 累積最後了結\n"
        "3296 勝華 | 收盤: 8.12 | 注意事由: 財務報告"
    )


def test_warning_missing_fields_fall_back_to_placeholders():
    mcp, _ = _register(_FakeClient([{"SecuritiesCompanyCode": "6205", "CompanyName": "巨人"}]))
    out = _fn(mcp, "get_otc_warning_stocks")()
    assert "6205 巨人 | 收盤: - | 注意事由: -" in out


def test_warning_stock_no_keeps_only_that_stock():
    body = [
        {"SecuritiesCompanyCode": "6205", "CompanyName": "巨人", "TradingInformation": "累積最後了結", "ClosePrice": "45.6"},
        {"SecuritiesCompanyCode": "3296", "CompanyName": "勝華", "TradingInformation": "財務報告", "ClosePrice": "8.12"},
    ]
    mcp, _ = _register(_FakeClient(body))
    assert _fn(mcp, "get_otc_warning_stocks")(stock_no="6205") == (
        "【上櫃注意股票】（共 1 筆）\n"
        "\n"
        "6205 巨人 | 收盤: 45.6 | 注意事由: 累積最後了結"
    )


def test_warning_stock_no_not_present_names_the_code():
    body = [{"SecuritiesCompanyCode": "3296", "CompanyName": "勝華", "TradingInformation": "x", "ClosePrice": "8"}]
    mcp, _ = _register(_FakeClient(body))
    assert _fn(mcp, "get_otc_warning_stocks")(stock_no="9999") == "上櫃股票代號 9999 目前不在注意名單"


# --- disposal: empty ---


def test_disposal_empty_reply_has_its_own_message():
    mcp, _ = _register(_FakeClient([]))
    assert _fn(mcp, "get_otc_disposal_stocks")() == "目前無上櫃處置股票資料"


# --- disposal: render ---


def test_disposal_renders_header_and_one_line_per_stock():
    body = [
        {"SecuritiesCompanyCode": "6205", "CompanyName": "巨人", "DispositionPeriod": "1151001～1151015", "DispositionReasons": "注意股票"},
    ]
    mcp, _ = _register(_FakeClient(body))
    assert _fn(mcp, "get_otc_disposal_stocks")() == (
        "【上櫃處置股票】（共 1 筆）\n"
        "\n"
        "6205 巨人 | 處置期間: 1151001～1151015 | 原因: 注意股票"
    )


def test_disposal_missing_fields_fall_back_to_placeholders():
    mcp, _ = _register(_FakeClient([{"SecuritiesCompanyCode": "6205", "CompanyName": "巨人"}]))
    out = _fn(mcp, "get_otc_disposal_stocks")()
    assert "6205 巨人 | 處置期間: - | 原因: -" in out


def test_disposal_stock_no_not_present_names_the_code():
    body = [{"SecuritiesCompanyCode": "3296", "CompanyName": "勝華", "DispositionPeriod": "x", "DispositionReasons": "y"}]
    mcp, _ = _register(_FakeClient(body))
    assert _fn(mcp, "get_otc_disposal_stocks")(stock_no="9999") == "上櫃股票代號 9999 目前不在處置名單"
