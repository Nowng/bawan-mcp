"""Contract tests for the margin balance tool (bawan.chips.margin_balance).

Pins the reference behaviour of TWSEMCPServer/tools/history/margin_balance.py: the
MAX_RETRY_DAYS=7 walk-back with its for/else message, the 原查詢/實際資料日 note, the
market totals block (suppressed by any local filter), the 欄位 header built from
DETAIL_FIELDS, and the exact rendered rows (padded 註記 kept as published).
"""

import asyncio

from fastmcp import FastMCP

from bawan.chips import margin_balance
from bawan.platform.registry import RegisteredTools, ToolRegistrar

TOOL_NAME = "get_margin_balance"


class _StubClient:
    """Records fetch_json calls; replies from a queue of canned bodies. The last body repeats
    once the queue is exhausted, so one FAIL body can serve a whole walk-back."""

    def __init__(self, *bodies):
        self._bodies = list(bodies)
        self.calls = []

    def fetch_json(self, url, **kwargs):
        self.calls.append((url, kwargs))
        if not self._bodies:
            raise AssertionError("no canned body left for this call")
        if len(self._bodies) > 1:
            return self._bodies.pop(0)
        return self._bodies[0]


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    margin_balance.register_tools(registrar, client=client)
    return mcp, registered


def _tool(mcp, name):
    return asyncio.run(mcp.get_tool(name))


def _fn(mcp, name):
    return _tool(mcp, name).fn


_DETAIL_FIELDS = ["代號", "名稱", "買進", "賣出", "現金償還", "前日餘額", "今日餘額", "次一營業日限額",
                  "買進", "賣出", "現券償還", "前日餘額", "今日餘額", "次一營業日限額", "資券互抵", "註記"]
_FIELDS_LINE = "欄位: " + " | ".join(_DETAIL_FIELDS) + "\n"

ROW_2330 = ["2330", "台積電",
            "1,000", "2,000", "300", "4,000", "5,000", "6,000",   # 融資 買進/賣出/現金償還/前日/今日/次一限額
            "10", "20", "30", "40", "50", "60",                   # 融券 買進/賣出/現券償還/前日/今日/次一限額
            "7", "OX "]
ROW_0050 = ["0050", "元大台灣50",
            "22", "41", "0", "929", "910", "554,750",
            "5", "11", "0", "211", "217", "554,750",
            "0", " "]

TOTALS_ROW = ["融資(交易單位)", "209,142", "218,874", "4,722", "8,738,199", "8,723,745"]


def _payload(*rows, stat="OK", date="20250103", with_totals=True):
    tables = []
    if with_totals:
        tables.append({"title": "114年01月03日 信用交易統計",
                       "fields": ["項目", "買進", "賣出", "現金(券)償還", "前日餘額", "今日餘額"],
                       "data": [TOTALS_ROW]})
    tables.append({"title": "114年01月03日 融資融券彙總 (全部)",
                   "groups": [{"title": "股票", "span": 2}, {"title": "融資", "span": 6},
                              {"title": "融券", "span": 6}, {"title": "", "span": 1}, {"title": "", "span": 1}],
                   "fields": ["代號", "名稱", "買進", "賣出", "現金償還", "前日餘額", "今日餘額", "次一營業日限額",
                              "買進", "賣出", "現券償還", "前日餘額", "今日餘額", "次一營業日限額", "資券互抵", "註記"],
                   "data": list(rows)})
    return {"stat": stat, "date": date, "tables": tables}


_ROW_2330_OUT = ("2330 | 台積電 | 1,000 | 2,000 | 300 | 4,000 | 5,000 | 6,000 | "
                 "10 | 20 | 30 | 40 | 50 | 60 | 7 | OX ")


def test_registers_the_tool_with_the_twse_tag():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == {TOOL_NAME}
    assert registered.tags[TOOL_NAME] == frozenset({"twse"})
    assert registered.structured == set()


def test_tool_schema_defaults():
    mcp, _ = _register(_StubClient())
    params = _tool(mcp, TOOL_NAME).parameters
    assert params.get("required", []) == []
    props = params["properties"]
    assert set(props) == {"date", "stock_no", "name", "limit", "offset"}
    assert props["date"]["default"] == ""
    assert props["stock_no"]["default"] == ""
    assert props["name"]["default"] == ""
    assert props["limit"]["default"] == 50
    assert props["offset"]["default"] == 0


def test_without_a_date_the_latest_day_is_queried_and_fully_rendered():
    client = _StubClient(_payload(ROW_2330))
    mcp, _ = _register(client)
    out = _fn(mcp, TOOL_NAME)()
    assert out == (
        "【融資融券餘額 - 20250103】（共 1 筆）\n"
        "\n"
        "全市場信用交易統計（買進/賣出/償還/前日餘額/今日餘額）:\n"
        "  融資(交易單位) | 209,142 | 218,874 | 4,722 | 8,738,199 | 8,723,745\n"
        "\n"
        + _FIELDS_LINE + "\n"
        + _ROW_2330_OUT
    )
    url, kwargs = client.calls[0]
    assert url.endswith("/exchangeReport/MI_MARGN")
    assert kwargs["params"] == {"response": "json", "selectType": "ALL"}


def test_served_date_empty_falls_back_to_the_label():
    mcp, _ = _register(_StubClient(_payload(ROW_2330, date="")))
    out = _fn(mcp, TOOL_NAME)()
    assert out.startswith("【融資融券餘額 - 最新交易日】（共 1 筆）")


def test_walk_back_finds_the_nearest_trading_day_and_notes_it():
    client = _StubClient(
        _payload(stat="FAIL"),
        _payload(stat="FAIL"),
        _payload(ROW_2330, date="20250104"),
    )
    mcp, _ = _register(client)
    out = _fn(mcp, TOOL_NAME)(date="20250106")
    assert out.startswith("【融資融券餘額 - 20250104】（原查詢 20250106，實際資料日 20250104）（共 1 筆）")
    tried = [c[1]["params"]["date"] for c in client.calls]
    assert tried == ["20250106", "20250105", "20250104"]


def test_walk_back_gives_up_after_seven_days():
    client = _StubClient(_payload(stat="FAIL"))
    mcp, _ = _register(client)
    assert _fn(mcp, TOOL_NAME)(date="20250106") == "查無 20250106 前後的融資融券資料"
    assert len(client.calls) == 7  # MAX_RETRY_DAYS, for/else on exhaustion


def test_latest_day_without_data_has_its_own_message():
    mcp, _ = _register(_StubClient(_payload(stat="FAIL")))
    assert _fn(mcp, TOOL_NAME)() == "查無最新交易日的融資融券資料"


def test_day_without_detail_rows_has_its_own_message():
    mcp, _ = _register(_StubClient(_payload(with_totals=False)))
    assert _fn(mcp, TOOL_NAME)() == "查無 20250103 的融資融券資料"


def test_stock_no_filter_is_local_and_suppresses_the_totals_block():
    client = _StubClient(_payload(ROW_2330, ROW_0050))
    mcp, _ = _register(client)
    out = _fn(mcp, TOOL_NAME)(stock_no=" 2330 ")
    assert "全市場信用交易統計" not in out
    assert "共 1 筆" in out and _ROW_2330_OUT in out and "0050" not in out
    assert _fn(mcp, TOOL_NAME)(stock_no="9999") == "查無股票代號 9999 在 20250103 的融資融券資料"


def test_name_filter_is_a_substring_match_and_suppresses_the_totals_block():
    client = _StubClient(_payload(ROW_2330, ROW_0050))
    mcp, _ = _register(client)
    out = _fn(mcp, TOOL_NAME)(name="積電")
    assert "全市場信用交易統計" not in out
    assert "共 1 筆" in out and "2330 | 台積電" in out and "0050" not in out
    assert _fn(mcp, TOOL_NAME)(name="聯發科") == "查無名稱包含「聯發科」的股票在 20250103 的融資融券資料"


def test_pagination_span_and_more_footer():
    mcp, _ = _register(_StubClient(_payload(ROW_2330, ROW_0050, with_totals=False)))
    out = _fn(mcp, TOOL_NAME)(limit=1)
    assert out == (
        "【融資融券餘額 - 20250103】（共 2 筆，顯示第 1–1 筆）\n"
        "\n"
        + _FIELDS_LINE + "\n"
        + _ROW_2330_OUT + "\n"
        "\n"
        "... 還有 1 筆，使用 offset=1 查看更多"
    )


def test_offset_past_the_end_reports_the_range():
    mcp, _ = _register(_StubClient(_payload(ROW_2330, ROW_0050, with_totals=False)))
    assert _fn(mcp, TOOL_NAME)(offset=5) == "offset=5 已超出範圍，20250103 的融資融券資料共 2 筆。"
