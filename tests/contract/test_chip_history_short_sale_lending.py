"""Contract tests for the short-sale / securities-lending tools (bawan.chips.short_sale_lending).

Pins the reference behaviour of TWSEMCPServer/tools/history/short_sale_lending.py: the two
exact rendered layouts of the 借券 group (new since 2012-03-19, old until 2012-03-16), the
合計 row exclusion, the local filters, pagination, and the 查無 messages.
"""

import asyncio

from fastmcp import FastMCP

from bawan.chips import short_sale_lending
from bawan.platform.registry import RegisteredTools, ToolRegistrar

TOOL_NAMES = {"get_short_sale_lending_balance_history", "get_short_sale_lending_trades_history"}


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
    short_sale_lending.register_tools(registrar, client=client)
    return mcp, registered


def _tool(mcp, name):
    return asyncio.run(mcp.get_tool(name))


def _fn(mcp, name):
    return _tool(mcp, name).fn


# --- TWT93U: 信用額度總量管制餘額表 ---

_BAL_GROUPS_NEW = [{"title": "股票", "span": 2}, {"title": "融券", "span": 6},
                   {"title": "借券賣出", "span": 6}, {"title": "", "span": 1}]
_BAL_FIELDS_NEW = ["代號", "名稱", "前日餘額", "賣出", "買進", "現券", "今日餘額", "次一營業日限額",
                   "前日餘額", "當日賣出", "當日還券", "當日調整", "當日餘額", "次一營業日可限額", "備註"]
_BAL_GROUPS_OLD = [{"title": "股票", "span": 2}, {"title": "融券", "span": 6},
                   {"title": "借券賣出", "span": 5}, {"title": "", "span": 1}]
_BAL_FIELDS_OLD = ["代號", "名稱", "前日餘額", "賣出", "買進", "現券", "今日餘額", "次一營業日限額",
                   "前日餘額", "賣出", "庫存異動", "今日餘額", "可使用額度", "備註"]

# 2330, new layout (since 2012-03-19): 融券 six figures + 借券 six figures + 備註
ROW_BAL_NEW = ["2330", "台積電", "211,000", "11,000", "5,000", "0", "217,000", "554,750,000",
               "21,992,000", "0", "99,000", "0", "21,893,000", "2,682,623", " "]
# 0050, old layout (until 2012-03-16): 借券 five figures
ROW_BAL_OLD = ["0050", "元大台灣50", "211,000", "11,000", "5,000", "0", "217,000", "554,750,000",
               "21,992,000", "0", "1,000", "21,893,000", "5,000,000", " "]
ROW_BAL_2317 = ["2317", "鴻海", "100,000", "5,000", "2,000", "0", "103,000", "500,000,000",
                "10,000,000", "1,000", "50,000", "0", "10,050,000", "1,000,000", " "]
ROW_TOTALS = ["", "合計", "0", "0", "0", "0", "0", "0", "0", "0", "0", "0", "0", "0", " "]


def _payload_bal(*rows, stat="OK", date="20250103", title="114年01月03日 信用額度總量管制餘額表",
                 old=False):
    return {
        "stat": stat, "date": date, "title": title,
        "fields": _BAL_FIELDS_OLD if old else _BAL_FIELDS_NEW,
        "groups": _BAL_GROUPS_OLD if old else _BAL_GROUPS_NEW,
        "data": list(rows),
    }


def test_registers_both_tools_with_the_twse_tag():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"twse"}) for tags in registered.tags.values())
    assert registered.structured == set()


def test_both_tool_schemas_require_date():
    mcp, _ = _register(_StubClient())
    for name in TOOL_NAMES:
        params = _tool(mcp, name).parameters
        assert params["required"] == ["date"], name
        props = params["properties"]
        assert props["stock_no"]["default"] == ""
        assert props["name"]["default"] == ""
        assert props["limit"]["default"] == 50
        assert props["offset"]["default"] == 0


def test_balance_requests_twt93u_and_renders_the_new_lending_layout():
    client = _StubClient(_payload_bal(ROW_BAL_NEW, ROW_TOTALS))
    mcp, _ = _register(client)
    out = _fn(mcp, "get_short_sale_lending_balance_history")(date="20250103")
    assert out == (
        "【114年01月03日 信用額度總量管制餘額表】（共 1 筆）\n"
        "\n"
        "2330 台積電\n"
        "  融券: 前日211,000 賣出11,000 買進5,000 現券0 今日217,000 次日限額554,750,000\n"
        "  借券: 前日21,992,000 當日賣出0 當日還券99,000 調整0 當日21,893,000 次日可限額2,682,623"
    )
    url, kwargs = client.calls[0]
    assert url.endswith("/rwd/zh/marginTrading/TWT93U")
    assert kwargs["params"] == {"response": "json", "date": "20250103", "selectType": "ALL"}


def test_balance_renders_the_old_lending_layout():
    mcp, _ = _register(_StubClient(_payload_bal(ROW_BAL_OLD, old=True)))
    out = _fn(mcp, "get_short_sale_lending_balance_history")(date="20111230")
    assert (
        "0050 元大台灣50\n"
        "  融券: 前日211,000 賣出11,000 買進5,000 現券0 今日217,000 次日限額554,750,000\n"
        "  借券: 前日21,992,000 賣出0 庫存異動1,000 今日21,893,000 可使用額度5,000,000"
    ) in out


def test_balance_title_falls_back_to_the_date():
    mcp, _ = _register(_StubClient(_payload_bal(ROW_BAL_NEW, title="")))
    out = _fn(mcp, "get_short_sale_lending_balance_history")(date="20250103")
    assert out.startswith("【20250103 信用額度總量管制餘額表】（共 1 筆）\n")


def test_balance_stat_not_ok_message():
    mcp, _ = _register(_StubClient(_payload_bal(ROW_BAL_NEW, stat="FAIL")))
    assert _fn(mcp, "get_short_sale_lending_balance_history")(date="20250103") == (
        "查無 20250103 的信用額度總量管制餘額資料，請確認該日期為交易日（非假日或週末）"
    )


def test_balance_empty_rows_message():
    mcp, _ = _register(_StubClient(_payload_bal()))
    assert _fn(mcp, "get_short_sale_lending_balance_history")(date="20250103") == (
        "查無 20250103 的信用額度總量管制餘額資料"
    )


def test_balance_stock_no_and_name_filters():
    mcp, _ = _register(_StubClient(_payload_bal(ROW_BAL_NEW, ROW_BAL_2317)))
    out = _fn(mcp, "get_short_sale_lending_balance_history")(date="20250103", stock_no="2330")
    assert "共 1 筆" in out and "2330 台積電" in out and "2317" not in out
    assert _fn(mcp, "get_short_sale_lending_balance_history")(date="20250103", stock_no="9999") == (
        "查無股票代號 9999 在 20250103 的信用額度總量管制餘額資料"
    )
    out = _fn(mcp, "get_short_sale_lending_balance_history")(date="20250103", name="積電")
    assert "共 1 筆" in out and "2330" in out
    assert _fn(mcp, "get_short_sale_lending_balance_history")(date="20250103", name="聯發科") == (
        "查無名稱包含「聯發科」的股票在 20250103 的信用額度總量管制餘額資料"
    )


def test_balance_pagination_and_offset_range():
    mcp, _ = _register(_StubClient(_payload_bal(ROW_BAL_NEW, ROW_BAL_2317)))
    out = _fn(mcp, "get_short_sale_lending_balance_history")(date="20250103", limit=1)
    assert out == (
        "【114年01月03日 信用額度總量管制餘額表】（共 2 筆，顯示第 1–1 筆）\n"
        "\n"
        "2330 台積電\n"
        "  融券: 前日211,000 賣出11,000 買進5,000 現券0 今日217,000 次日限額554,750,000\n"
        "  借券: 前日21,992,000 當日賣出0 當日還券99,000 調整0 當日21,893,000 次日可限額2,682,623\n"
        "\n"
        "... 還有 1 筆，使用 offset=1 查看更多"
    )
    assert _fn(mcp, "get_short_sale_lending_balance_history")(date="20250103", offset=5) == (
        "offset=5 已超出範圍，20250103 的信用額度總量管制餘額資料共 2 筆。"
    )


# --- TWTASU: 當日融券賣出與借券賣出成交量值 ---

ROW_TRADE_2330 = ["2330   台積電      ", "11", "2,155,050", "0", "0"]
ROW_TRADE_0050 = ["0050   元大台灣50    ", "5", "1,000,000", "2", "400,000"]
ROW_TRADE_TOTALS = ["合計", "21,933", "1,992,535,570", "0", "0"]


def _payload_trades(*rows, stat="OK", date="20250103",
                    title="114年01月03日當日融券賣出與借券賣出成交量值"):
    return {
        "stat": stat, "date": date, "title": title,
        "groups": [{"start": 0, "span": 1, "title": ""}, {"start": 1, "span": 2, "title": "融券賣出成交"},
                   {"start": 3, "span": 2, "title": "借券賣出成交"}],
        "fields": ["證券名稱", "數量", "金額", "數量", "金額"],
        "data": list(rows),
    }


def test_trades_requests_twtasu_and_renders_each_row():
    client = _StubClient(_payload_trades(ROW_TRADE_2330, ROW_TRADE_TOTALS))
    mcp, _ = _register(client)
    out = _fn(mcp, "get_short_sale_lending_trades_history")(date="20250103")
    assert out == (
        "【114年01月03日當日融券賣出與借券賣出成交量值】（共 1 筆）\n"
        "\n"
        "2330 台積電 | 融券賣出: 量11 金額2,155,050 | 借券賣出: 量0 金額0"
    )
    url, kwargs = client.calls[0]
    assert url.endswith("/rwd/zh/afterTrading/TWTASU")
    assert kwargs["params"] == {"response": "json", "date": "20250103"}


def test_trades_title_falls_back_to_the_date():
    mcp, _ = _register(_StubClient(_payload_trades(ROW_TRADE_2330, title="")))
    out = _fn(mcp, "get_short_sale_lending_trades_history")(date="20250103")
    assert out.startswith("【20250103 當日融券賣出與借券賣出成交量值】（共 1 筆）\n")


def test_trades_stat_not_ok_message():
    mcp, _ = _register(_StubClient(_payload_trades(ROW_TRADE_2330, stat="FAIL")))
    assert _fn(mcp, "get_short_sale_lending_trades_history")(date="20250103") == (
        "查無 20250103 的融券借券賣出成交量值資料，請確認該日期為交易日（非假日或週末）"
    )


def test_trades_empty_rows_message():
    mcp, _ = _register(_StubClient(_payload_trades()))
    assert _fn(mcp, "get_short_sale_lending_trades_history")(date="20250103") == (
        "查無 20250103 的融券借券賣出成交量值資料"
    )


def test_trades_stock_no_and_name_filters():
    mcp, _ = _register(_StubClient(_payload_trades(ROW_TRADE_2330, ROW_TRADE_0050)))
    out = _fn(mcp, "get_short_sale_lending_trades_history")(date="20250103", stock_no="2330")
    assert "共 1 筆" in out and "2330 台積電" in out and "0050" not in out
    assert _fn(mcp, "get_short_sale_lending_trades_history")(date="20250103", stock_no="9999") == (
        "查無股票代號 9999 在 20250103 的融券借券賣出成交量值資料"
    )
    out = _fn(mcp, "get_short_sale_lending_trades_history")(date="20250103", name="積電")
    assert "共 1 筆" in out and "2330" in out
    assert _fn(mcp, "get_short_sale_lending_trades_history")(date="20250103", name="聯發科") == (
        "查無名稱包含「聯發科」的股票在 20250103 的融券借券賣出成交量值資料"
    )


def test_trades_pagination_and_offset_range():
    mcp, _ = _register(_StubClient(_payload_trades(ROW_TRADE_2330, ROW_TRADE_0050)))
    out = _fn(mcp, "get_short_sale_lending_trades_history")(date="20250103", limit=1)
    assert out == (
        "【114年01月03日當日融券賣出與借券賣出成交量值】（共 2 筆，顯示第 1–1 筆）\n"
        "\n"
        "2330 台積電 | 融券賣出: 量11 金額2,155,050 | 借券賣出: 量0 金額0\n"
        "\n"
        "... 還有 1 筆，使用 offset=1 查看更多"
    )
    assert _fn(mcp, "get_short_sale_lending_trades_history")(date="20250103", offset=5) == (
        "offset=5 已超出範圍，20250103 的融券借券賣出成交量值資料共 2 筆。"
    )
