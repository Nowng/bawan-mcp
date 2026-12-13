"""Contract tests for the OTC (TPEx) odd-lot (零股) tool (D5, node ``bawan.marketdata.otc-odd-lot``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the tool is driven
against a recording client that returns canned openapi rows. Verifies the faithful port of
``TWSEMCPServer/tools/otc/odd_lot.py``.
"""

import asyncio

from fastmcp import FastMCP

from bawan.market_data.otc import odd_lot
from bawan.platform.registry import RegisteredTools, ToolRegistrar


TOOL_NAMES = {"get_otc_odd_lot"}
ODD_LOT_URL = "https://www.tpex.org.tw/openapi/v1/tpex_odd_stock"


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
    odd_lot.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def _row(code, name, price, volume, amount):
    return {"SecuritiesCompanyCode": code, "CompanyName": name,
            "Price": price, "TradeVolume": volume, "TradeAmount": amount}


# --- registration ---


def test_registers_exactly_one_tool():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"twse", "tpex"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- wiring ---


def test_fetches_the_tpex_openapi_odd_lot_url():
    client = _FakeClient([])
    mcp, _ = _register(client)
    _fn(mcp, "get_otc_odd_lot")()
    assert client.calls == [(ODD_LOT_URL, None)]


# --- empty ---


def test_empty_reply_has_its_own_message():
    mcp, _ = _register(_FakeClient([]))
    assert _fn(mcp, "get_otc_odd_lot")() == "查無上櫃零股交易資料"


# --- rendering ---


def test_renders_header_and_one_line_per_stock():
    body = [_row("3008", "大立光", "2500.00", "1234", "3085000"),
            _row("2330", "台積電", "950.00", "5678", "5393700")]
    mcp, _ = _register(_FakeClient(body))
    assert _fn(mcp, "get_otc_odd_lot")() == (
        "【上櫃零股交易行情】（共 2 筆）\n"
        "\n"
        "3008 大立光 | 價: 2500.00 | 股數: 1234 | 金額: 3085000\n"
        "2330 台積電 | 價: 950.00 | 股數: 5678 | 金額: 5393700"
    )


def test_missing_fields_fall_back_to_placeholders():
    mcp, _ = _register(_FakeClient([{"SecuritiesCompanyCode": "3008", "CompanyName": "大立光"}]))
    out = _fn(mcp, "get_otc_odd_lot")()
    assert "3008 大立光 | 價: - | 股數: - | 金額: -" in out


# --- stock_no filter ---


def test_stock_no_keeps_only_that_stock():
    body = [_row("3008", "大立光", "2500.00", "1234", "3085000"),
            _row("2330", "台積電", "950.00", "5678", "5393700")]
    mcp, _ = _register(_FakeClient(body))
    assert _fn(mcp, "get_otc_odd_lot")(stock_no="3008") == (
        "【上櫃零股交易行情】（共 1 筆）\n"
        "\n"
        "3008 大立光 | 價: 2500.00 | 股數: 1234 | 金額: 3085000"
    )


def test_stock_no_not_present_names_the_code():
    body = [_row("2330", "台積電", "950.00", "5678", "5393700")]
    mcp, _ = _register(_FakeClient(body))
    assert _fn(mcp, "get_otc_odd_lot")(stock_no="9999") == "查無上櫃股票代號 9999 的零股交易資料"


# --- pagination ---


def test_a_partial_page_shows_span_and_more_footer():
    body = [_row(f"30{0:02d}", f"股票{i}", "1", "1", "1") for i in range(5)]
    mcp, _ = _register(_FakeClient(body))
    out = _fn(mcp, "get_otc_odd_lot")(limit=2, offset=0)
    assert out.startswith("【上櫃零股交易行情】（共 5 筆，顯示第 1–2 筆）\n")
    assert "... 還有 3 筆，使用 offset=2 查看更多" in out


def test_offset_past_the_last_row_is_out_of_range():
    body = [_row("3008", "大立光", "2500.00", "1234", "3085000") for _ in range(3)]
    mcp, _ = _register(_FakeClient(body))
    out = _fn(mcp, "get_otc_odd_lot")(limit=2, offset=10)
    assert out == "offset=10 已超出範圍，上櫃零股交易資料共 3 筆。"


def test_more_footer_is_suppressed_when_stock_no_is_given():
    # two rows share the code so a page of 1 still has a "more" left over; with stock_no set the
    # footer is suppressed (odd_lot.py: ``if paged.more() and not stock_no``).
    body = [_row("3008", "大立光", "2500", "1", "1"),
            _row("3008", "大立光", "2501", "2", "2"),
            _row("2330", "台積電", "950", "3", "3")]
    mcp, _ = _register(_FakeClient(body))
    out = _fn(mcp, "get_otc_odd_lot")(stock_no="3008", limit=1, offset=0)
    assert out == (
        "【上櫃零股交易行情】（共 2 筆，顯示第 1–1 筆）\n"
        "\n"
        "3008 大立光 | 價: 2500 | 股數: 1 | 金額: 1"
    )
    assert "查看更多" not in out
