"""Contract tests for the OTC (TPEx) market-index tool (D5, node ``bawan.marketdata.otc-index``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the tool is driven
against a recording client that returns canned openapi rows. Verifies the faithful port of
``TWSEMCPServer/tools/otc/index.py``.
"""

import asyncio

from fastmcp import FastMCP

from bawan.market_data.otc import index
from bawan.platform.registry import RegisteredTools, ToolRegistrar


TOOL_NAMES = {"get_otc_index"}
INDEX_URL = "https://www.tpex.org.tw/openapi/v1/tpex_index"


class _StubClient:
    pass


class _FakeClient:
    """Returns one canned body from ``fetch_json`` and records ``(url, params)`` per call."""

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
    index.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


# --- registration ---


def test_registers_exactly_one_tool():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"twse", "tpex"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- wiring ---


def test_fetches_the_tpex_openapi_index_url():
    client = _FakeClient([])
    mcp, _ = _register(client)
    _fn(mcp, "get_otc_index")()
    assert client.calls == [(INDEX_URL, None)]


# --- empty ---


def test_empty_reply_has_its_own_message():
    mcp, _ = _register(_FakeClient([]))
    assert _fn(mcp, "get_otc_index")() == "查無櫃買指數資料"


def test_non_list_reply_has_its_own_message():
    mcp, _ = _register(_FakeClient({"unexpected": "shape"}))
    assert _fn(mcp, "get_otc_index")() == "查無櫃買指數資料"


# --- rendering ---


def test_renders_header_and_one_line_per_index():
    body = [
        {"Date": "20260930", "Open": "220.0", "High": "222.0", "Low": "219.0", "Close": "221.0", "Change": "+2.0"},
        {"Date": "20260929", "Open": "218.0", "High": "220.0", "Low": "217.0", "Close": "219.0", "Change": "+1.0"},
    ]
    mcp, _ = _register(_FakeClient(body))
    assert _fn(mcp, "get_otc_index")() == (
        "【櫃買市場指數】（共 2 筆）\n"
        "\n"
        "20260930 | 開: 220.0 | 高: 222.0 | 低: 219.0 | 收: 221.0 | 漲跌: +2.0\n"
        "20260929 | 開: 218.0 | 高: 220.0 | 低: 217.0 | 收: 219.0 | 漲跌: +1.0"
    )


def test_missing_fields_fall_back_to_placeholders():
    mcp, _ = _register(_FakeClient([{"Date": "20260930"}]))
    out = _fn(mcp, "get_otc_index")()
    assert "20260930 | 開: - | 高: - | 低: - | 收: - | 漲跌: -" in out


# --- pagination ---


def test_a_partial_page_shows_span_and_more_footer():
    body = [{"Date": f"202609{d:02d}", "Open": "1", "High": "2", "Low": "0.5", "Close": "1.5", "Change": "+1"}
            for d in range(1, 6)]
    mcp, _ = _register(_FakeClient(body))
    out = _fn(mcp, "get_otc_index")(limit=2, offset=0)
    assert out.startswith("【櫃買市場指數】（共 5 筆，顯示第 1–2 筆）\n")
    assert "... 還有 3 筆，使用 offset=2 查看更多" in out
    assert "20260903" not in out  # only the first page is served


def test_offset_past_the_last_row_is_out_of_range():
    body = [{"Date": "20260930", "Open": "1", "High": "2", "Low": "0.5", "Close": "1.5", "Change": "+1"}
            for _ in range(3)]
    mcp, _ = _register(_FakeClient(body))
    out = _fn(mcp, "get_otc_index")(limit=2, offset=10)
    assert out == "offset=10 已超出範圍，櫃買指數資料共 3 筆。"
