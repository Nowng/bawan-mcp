"""Contract tests for the foreign holdings tool (bawan.chips.foreign_holdings_history).

Pins the reference behaviour of TWSEMCPServer/tools/history/foreign_holdings_history.py:
the exact rendered strings (including the leading space in the data_type passed to
format_list_response), the ratio sort with missing ratios last, the local stock/name
filters keyed on the served date, and the pagination replies.
"""

import asyncio

from fastmcp import FastMCP

from bawan.chips import foreign_holdings_history
from bawan.platform.registry import RegisteredTools, ToolRegistrar

TOOL_NAME = "get_foreign_holdings"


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
    foreign_holdings_history.register_tools(registrar, client=client)
    return mcp, registered


def _tool(mcp, name):
    return asyncio.run(mcp.get_tool(name))


def _fn(mcp, name):
    return _tool(mcp, name).fn


_FIELDS = [
    "證券代號", "證券名稱", "國際證券編碼", "發行股數",
    "外資及陸資尚可投資股數", "全體外資及陸資持有股數",
    "外資及陸資尚可投資比率", "全體外資及陸資持股比率",
    "外資及陸資共用法令投資上限比率", "陸資法令投資上限比率",
    "與前日異動原因(註)", "最近一次上市公司申報外資及陸資持股異動日期",
]

# ratios are JSON numbers, everything else a comma string (the published shape)
_ROWS = [
    ["0050", "元大台灣50", "TW0000050004", "2,219,000,000", "2,109,833,508", "109,166,492",
     95.08, 4.91, "100.00", "100.00", "", "113/07/01"],
    ["2330", "台積電", "TW0000233008", "25,967,000,000", "24,404,762,317", "21,634,620,873",
     93.98, 83.31, "100.00", "40.00", "", "113/12/05"],
]


def _payload(*rows, stat="OK", date="20250103", fields=None):
    return {
        "stat": stat,
        "date": date,
        "title": "114年01月03日 外資及陸資投資持股統計",
        "fields": fields if fields is not None else _FIELDS,
        "data": list(rows),
    }


def test_registers_the_tool_with_the_twse_tag():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == {TOOL_NAME}
    assert registered.tags[TOOL_NAME] == frozenset({"twse"})
    assert registered.structured == set()


def test_tool_schema_has_no_required_params_and_defaults_the_rest():
    mcp, _ = _register(_StubClient())
    params = _tool(mcp, TOOL_NAME).parameters
    assert params.get("required", []) == []
    props = params["properties"]
    assert set(props) == {"date", "stock_no", "name", "sort_by", "limit", "offset"}
    assert props["date"]["default"] == ""
    assert props["stock_no"]["default"] == ""
    assert props["name"]["default"] == ""
    assert props["sort_by"]["default"] == "code"
    assert sorted(props["sort_by"]["enum"]) == ["code", "ratio"]
    assert props["limit"]["default"] == 50
    assert props["offset"]["default"] == 0


def test_no_date_omits_the_date_param():
    client = _StubClient(_payload(*_ROWS))
    mcp, _ = _register(client)
    _fn(mcp, TOOL_NAME)()
    url, kwargs = client.calls[0]
    assert url.endswith("/rwd/zh/fund/MI_QFIIS")
    assert kwargs["params"] == {"response": "json", "selectType": "ALLBUT0999"}


def test_given_date_goes_to_the_server():
    client = _StubClient(_payload(*_ROWS))
    mcp, _ = _register(client)
    _fn(mcp, TOOL_NAME)(date="20250103")
    assert client.calls[0][1]["params"] == {
        "response": "json", "selectType": "ALLBUT0999", "date": "20250103"}


def test_renders_the_published_ratios_and_share_counts():
    mcp, _ = _register(_StubClient(_payload(*_ROWS)))
    out = _fn(mcp, TOOL_NAME)()
    assert out == (
        "共有 2 筆 20250103 上市股票外資及陸資持股：\n"
        "\n"
        "0050 元大台灣50 | 外資持股比率:4.91% | 尚可投資比率:95.08% | 投資上限:100.00% | "
        "持有股數:109,166,492 | 發行股數:2,219,000,000\n"
        "2330 台積電 | 外資持股比率:83.31% | 尚可投資比率:93.98% | 投資上限:100.00% | "
        "持有股數:21,634,620,873 | 發行股數:25,967,000,000\n"
    )


def test_ratio_sort_orders_by_held_pct_desc_and_labels_the_header():
    mcp, _ = _register(_StubClient(_payload(*_ROWS)))
    out = _fn(mcp, TOOL_NAME)(sort_by="ratio")
    assert out.startswith("共有 2 筆 20250103 上市股票外資及陸資持股，依持股比率由高到低：\n")
    lines = out.splitlines()
    assert lines[2].startswith("2330 台積電")  # 83.31 > 4.91
    assert lines[3].startswith("0050 元大台灣50")


def test_ratio_sort_puts_missing_ratios_last():
    rows = list(_ROWS)
    rows[1][7] = None  # 台積電 without a published 持股比率
    mcp, _ = _register(_StubClient(_payload(*rows)))
    out = _fn(mcp, TOOL_NAME)(sort_by="ratio")
    lines = out.splitlines()
    assert lines[2].startswith("0050 元大台灣50")
    assert "外資持股比率:--%" in lines[3] and lines[3].startswith("2330 台積電")


def test_stat_not_ok_names_the_label():
    mcp, _ = _register(_StubClient(_payload(*_ROWS, stat="FAIL")))
    assert _fn(mcp, TOOL_NAME)() == (
        "查無 最新交易日 的外資及陸資持股資料，請確認該日期為交易日（非假日或週末）"
    )
    mcp, _ = _register(_StubClient(_payload(*_ROWS, stat="FAIL")))
    assert _fn(mcp, TOOL_NAME)(date="20250103") == (
        "查無 20250103 的外資及陸資持股資料，請確認該日期為交易日（非假日或週末）"
    )


def test_ok_without_rows_has_its_own_message():
    mcp, _ = _register(_StubClient(_payload()))
    assert _fn(mcp, TOOL_NAME)() == "查無 最新交易日 的外資及陸資持股資料"


def test_stock_no_filter_matches_after_strip_and_reports_the_served_date():
    mcp, _ = _register(_StubClient(_payload(*_ROWS)))
    out = _fn(mcp, TOOL_NAME)(stock_no=" 2330 ")
    assert "共有 1 筆" in out and "2330 台積電" in out and "0050" not in out
    assert _fn(mcp, TOOL_NAME)(stock_no="9999") == (
        "查無股票代號 9999 在 20250103 的外資及陸資持股資料"
    )


def test_name_filter_is_a_substring_match():
    mcp, _ = _register(_StubClient(_payload(*_ROWS)))
    out = _fn(mcp, TOOL_NAME)(name="積電")
    assert "共有 1 筆" in out and "2330 台積電" in out and "0050" not in out
    assert _fn(mcp, TOOL_NAME)(name="聯發科") == (
        "查無名稱包含「聯發科」的股票在 20250103 的外資及陸資持股資料"
    )


def test_pagination_span_and_more_footer():
    mcp, _ = _register(_StubClient(_payload(*_ROWS)))
    out = _fn(mcp, TOOL_NAME)(limit=1)
    assert out == (
        "共有 2 筆 20250103 上市股票外資及陸資持股：（顯示第 1–1 筆）\n"
        "\n"
        "0050 元大台灣50 | 外資持股比率:4.91% | 尚可投資比率:95.08% | 投資上限:100.00% | "
        "持有股數:109,166,492 | 發行股數:2,219,000,000\n"
        "\n"
        "... 還有 1 筆，使用 offset=1 查看更多"
    )


def test_offset_past_the_end_reports_the_range():
    mcp, _ = _register(_StubClient(_payload(*_ROWS)))
    assert _fn(mcp, TOOL_NAME)(offset=5) == (
        "offset=5 已超出範圍， 20250103 上市股票外資及陸資持股共 2 筆。"
    )
