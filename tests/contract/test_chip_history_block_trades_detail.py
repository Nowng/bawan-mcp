"""Contract tests for the block trades detail tool (bawan.chips.block_trades_detail).

Pins the reference behaviour of TWSEMCPServer/tools/history/block_trades_detail.py: the
local-only stock filter (the BFIAUU endpoint has no server-side one), the 總計 row already
excluded by the source, exact rendered strings, pagination, and the 查無 messages.
"""

import asyncio

from fastmcp import FastMCP

from bawan.chips import block_trades_detail
from bawan.platform.registry import RegisteredTools, ToolRegistrar

TOOL_NAME = "get_block_trades_detail"


class _StubClient:
    """Records fetch_json calls; returns the single canned body given to it."""

    def __init__(self, body=None):
        self._body = body
        self.calls = []

    def fetch_json(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return self._body


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    block_trades_detail.register_tools(registrar, client=client)
    return mcp, registered


def _tool(mcp, name):
    return asyncio.run(mcp.get_tool(name))


def _fn(mcp, name):
    return _tool(mcp, name).fn


def _payload(*rows, title="114年01月03日 鉅額交易日成交資訊-單一證券", stat="OK"):
    return {
        "stat": stat,
        "date": "20250103",
        "title": title,
        "fields": ["證券代號", "證券名稱", "交易別", "成交價", "成交股數", "成交金額"],
        "data": list(rows),
    }


_ROWS = [
    ["2308", "台達電", "配對交易", "415.84", "287,920", "119,728,653"],
    ["2330", "台積電", "逐筆交易", "988", "1,000", "988,000"],
    ["總計", "", "", "", "1,930,000", "1,321,887,680"],
]


def test_registers_the_tool_with_the_twse_tag():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == {TOOL_NAME}
    assert registered.tags[TOOL_NAME] == frozenset({"twse"})
    assert registered.structured == set()


def test_tool_schema_requires_date_and_defaults_the_rest():
    mcp, _ = _register(_StubClient())
    params = _tool(mcp, TOOL_NAME).parameters
    assert params["required"] == ["date"]
    props = params["properties"]
    assert set(props) == {"date", "stock_no", "name", "limit", "offset"}
    assert props["stock_no"]["default"] == ""
    assert props["name"]["default"] == ""
    assert props["limit"]["default"] == 50
    assert props["offset"]["default"] == 0


def test_requests_the_bfiauu_json_url():
    client = _StubClient(_payload(*_ROWS))
    mcp, _ = _register(client)
    _fn(mcp, TOOL_NAME)(date="20250103")
    url, kwargs = client.calls[0]
    assert url.endswith("/rwd/zh/block/BFIAUU")
    assert kwargs["params"] == {"response": "json", "date": "20250103"}


def test_renders_every_trade_with_the_totals_row_excluded():
    mcp, _ = _register(_StubClient(_payload(*_ROWS)))
    assert _fn(mcp, TOOL_NAME)(date="20250103") == (
        "【114年01月03日 鉅額交易日成交資訊-單一證券】（共 2 筆）\n"
        "\n"
        "2308 台達電 | 配對交易 | 價:415.84 量:287,920 金額:119,728,653\n"
        "2330 台積電 | 逐筆交易 | 價:988 量:1,000 金額:988,000"
    )


def test_title_falls_back_to_the_date_when_the_reply_has_none():
    mcp, _ = _register(_StubClient(_payload(*_ROWS, title="")))
    out = _fn(mcp, TOOL_NAME)(date="20250103")
    assert out.startswith("【20250103 鉅額交易日成交資訊】（共 2 筆）\n")


def test_settlement_column_renders_after_the_trade_kind():
    payload = {
        "stat": "OK",
        "date": "20050404",
        "title": "",
        "fields": ["證券代號", "證券名稱", "交易別", "交割期別", "成交價", "成交股數", "成交金額"],
        "data": [["2308", "台達電", "配對交易", "T+2日交割", "415.84", "287,920", "119,728,653"]],
    }
    mcp, _ = _register(_StubClient(payload))
    out = _fn(mcp, TOOL_NAME)(date="20050404")
    assert "2308 台達電 | 配對交易 T+2日交割 | 價:415.84 量:287,920 金額:119,728,653" in out


def test_stat_not_ok_has_the_not_a_trading_day_message():
    mcp, _ = _register(_StubClient(_payload(*_ROWS, stat="FAIL")))
    assert _fn(mcp, TOOL_NAME)(date="20250103") == (
        "查無 20250103 的鉅額交易資料，請確認該日期為交易日（非假日或週末）"
    )


def test_empty_day_has_its_own_message():
    mcp, _ = _register(_StubClient(_payload()))
    assert _fn(mcp, TOOL_NAME)(date="20250103") == "查無 20250103 的鉅額交易資料"


def test_stock_no_filter_is_local_and_has_its_own_message():
    mcp, _ = _register(_StubClient(_payload(*_ROWS)))
    out = _fn(mcp, TOOL_NAME)(date="20250103", stock_no="2308")
    assert "共 1 筆" in out and "2308 台達電" in out and "2330" not in out
    assert _fn(mcp, TOOL_NAME)(date="20250103", stock_no="9999") == (
        "查無股票代號 9999 在 20250103 的鉅額交易資料"
    )


def test_name_filter_is_a_substring_match():
    mcp, _ = _register(_StubClient(_payload(*_ROWS)))
    out = _fn(mcp, TOOL_NAME)(date="20250103", name="積電")
    assert "共 1 筆" in out and "2330 台積電" in out and "2308" not in out
    assert _fn(mcp, TOOL_NAME)(date="20250103", name="聯發科") == (
        "查無名稱包含「聯發科」的股票在 20250103 的鉅額交易資料"
    )


def test_pagination_span_and_more_footer():
    mcp, _ = _register(_StubClient(_payload(*_ROWS)))
    assert _fn(mcp, TOOL_NAME)(date="20250103", limit=1) == (
        "【114年01月03日 鉅額交易日成交資訊-單一證券】（共 2 筆，顯示第 1–1 筆）\n"
        "\n"
        "2308 台達電 | 配對交易 | 價:415.84 量:287,920 金額:119,728,653\n"
        "\n"
        "... 還有 1 筆，使用 offset=1 查看更多"
    )


def test_offset_past_the_end_reports_the_range():
    mcp, _ = _register(_StubClient(_payload(*_ROWS)))
    assert _fn(mcp, TOOL_NAME)(date="20250103", offset=5) == (
        "offset=5 已超出範圍，20250103 的鉅額交易資料共 2 筆。"
    )
