"""Contract tests for the listed institutional tools (bawan.chips.institutional).

Pins the reference behaviour of TWSEMCPServer/tools/history/institutional.py: the CATEGORIES
map + industry-code rule (ToolError otherwise), the local "stock" 00-prefix drop, ranking via
f.net(sort_by), the split-group rendering (外資/外資自營商, 自行/避險 pairs only when both
present), and the exact rendered strings.
"""

import asyncio

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.chips import institutional
from bawan.platform.registry import RegisteredTools, ToolRegistrar

TOOL_NAMES = {"get_twse_institutional_investors_summary", "get_twse_institutional_investors_by_stock"}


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
    institutional.register_tools(registrar, client=client)
    return mcp, registered


def _tool(mcp, name):
    return asyncio.run(mcp.get_tool(name))


def _fn(mcp, name):
    return _tool(mcp, name).fn


# --- the 19-field T86 layout (since 2017-12-18), names exactly as sources/twse/t86.py builds them ---

FIELDS_19 = [
    "證券代號", "證券名稱",
    "外陸資買進股數(不含外資自營商)", "外陸資賣出股數(不含外資自營商)", "外陸資買賣超股數(不含外資自營商)",
    "外資自營商買進股數", "外資自營商賣出股數", "外資自營商買賣超股數",
    "投信買進股數", "投信賣出股數", "投信買賣超股數",
    "自營商買進股數(自行買賣)", "自營商賣出股數(自行買賣)", "自營商買賣超股數(自行買賣)",
    "自營商買進股數(避險)", "自營商賣出股數(避險)", "自營商買賣超股數(避險)",
    "自營商買賣超股數", "三大法人買賣超股數",
]

# the 12-field layout (to 2014-11-28): one 外資, one 自營商, no split groups
FIELDS_12 = [
    "證券代號", "證券名稱",
    "外資買進股數", "外資賣出股數", "外資買賣超股數",
    "投信買進股數", "投信賣出股數", "投信買賣超股數",
    "自營商買進股數", "自營商賣出股數", "自營商買賣超股數",
    "三大法人買賣超股數",
]


def _n(v):
    return f"{v:,}"


def _row19(code, name, ex, fde, trust, dself, dhedge, dnet, total):
    return [code, name, *(_n(x) for t in (ex, fde, trust, dself, dhedge) for x in t),
            _n(dnet), _n(total)]


# 2330: foreign combined net 12,000; trust 5,000; dealer total 2,000; total_net 19,000
ROW_2330 = _row19("2330", "台積電", (100000, 90000, 10000), (5000, 3000, 2000),
                  (20000, 15000, 5000), (8000, 7000, 1000), (3000, 2000, 1000), 2000, 19000)
# 0050: everything negative; foreign combined net -11,000; total_net -13,600
ROW_0050 = _row19("0050", "元大台灣50", (-50000, -40000, -10000), (-2000, -1000, -1000),
                  (-3000, -1000, -2000), (-500, -1000, -500), (100, 200, -100), -600, -13600)


def _payload19(*rows, stat="OK", date="20250103", title="114年01月03日 三大法人買賣超日報"):
    return {"stat": stat, "date": date, "title": title, "fields": FIELDS_19, "data": list(rows)}


def _payload12(*rows, stat="OK", date="20250103", title=""):
    return {"stat": stat, "date": date, "title": title, "fields": FIELDS_12, "data": list(rows)}


def test_registers_both_tools_with_the_twse_tag():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"twse"}) for tags in registered.tags.values())
    assert registered.structured == set()


def test_summary_schema_defaults():
    mcp, _ = _register(_StubClient())
    params = _tool(mcp, "get_twse_institutional_investors_summary").parameters
    assert params.get("required", []) == []
    props = params["properties"]
    assert set(props) == {"date", "category", "sort_by", "side", "limit", "offset"}
    assert props["date"]["default"] == ""
    assert props["category"]["default"] == ""
    assert props["sort_by"]["default"] == "total"
    assert sorted(props["sort_by"]["enum"]) == ["dealer", "foreign", "total", "trust"]
    assert props["side"]["default"] == "abs"
    assert sorted(props["side"]["enum"]) == ["abs", "buy", "sell"]
    assert props["limit"]["default"] == 50
    assert props["offset"]["default"] == 0


def test_by_stock_schema_requires_stock_no():
    mcp, _ = _register(_StubClient())
    params = _tool(mcp, "get_twse_institutional_investors_by_stock").parameters
    assert params["required"] == ["stock_no"]
    assert params["properties"]["date"]["default"] == ""


def test_categories_map_to_their_select_types():
    for category, select_type in [("", "ALLBUT0999"), ("stock", "ALLBUT0999"),
                                  ("etf", "0099P"), ("all", "ALL"),
                                  ("ETF", "0099P"), (" 24 ", "24"), ("24", "24")]:
        client = _StubClient(_payload19(ROW_2330))
        mcp, _ = _register(client)
        _fn(mcp, "get_twse_institutional_investors_summary")(date="20250103", category=category)
        assert client.calls[0][1]["params"]["selectType"] == select_type, category


def test_industry_codes_are_uppercased_and_bad_categories_raise_tool_error():
    assert institutional.select_type("24") == "24"
    assert institutional.select_type(" abc ") == "ABC"  # [0-9a-z]{2,7}, upper
    for bad in ["2", "12345678", "24!", "半導體", "sto ck"]:
        assert institutional.select_type(bad) is None, bad
    mcp, _ = _register(_StubClient(_payload19(ROW_2330)))
    with pytest.raises(ToolError) as exc:
        _fn(mcp, "get_twse_institutional_investors_summary")(category="2")
    assert str(exc.value) == "category 必須留空，或是 stock、etf、all、產業代碼（例如 24）"


def test_summary_sends_the_t86_url_and_date():
    client = _StubClient(_payload19(ROW_2330))
    mcp, _ = _register(client)
    _fn(mcp, "get_twse_institutional_investors_summary")(date="20250103")
    url, kwargs = client.calls[0]
    assert url.endswith("/rwd/zh/fund/T86")
    assert kwargs["params"] == {"response": "json", "selectType": "ALLBUT0999", "date": "20250103"}


def test_summary_renders_the_ranked_rows():
    mcp, _ = _register(_StubClient(_payload19(ROW_2330, ROW_0050)))
    out = _fn(mcp, "get_twse_institutional_investors_summary")(date="20250103")
    assert out == (
        "【114年01月03日 三大法人買賣超日報】依三大法人合計買賣超絕對值排序，單位：股（共 2 支）\n"
        "\n"
        "2330 台積電 | 外資: 12,000 | 投信: 5,000 | 自營: 2,000 | 合計: 19,000\n"
        "0050 元大台灣50 | 外資: -11,000 | 投信: -2,000 | 自營: -600 | 合計: -13,600"
    )


def test_summary_title_falls_back_to_the_label():
    mcp, _ = _register(_StubClient(_payload19(ROW_2330, title="")))
    out = _fn(mcp, "get_twse_institutional_investors_summary")(date="20250103")
    assert out.startswith("【20250103 三大法人買賣超日報】依")


def test_buy_side_keeps_only_positive_nets_sorted_down():
    mcp, _ = _register(_StubClient(_payload19(ROW_2330, ROW_0050)))
    out = _fn(mcp, "get_twse_institutional_investors_summary")(date="20250103", side="buy")
    assert "共 1 支" in out and "2330 台積電" in out and "0050" not in out


def test_sell_side_keeps_only_negative_nets_largest_sell_first():
    mcp, _ = _register(_StubClient(_payload19(ROW_2330, ROW_0050)))
    out = _fn(mcp, "get_twse_institutional_investors_summary")(date="20250103", side="sell")
    assert "共 1 支" in out and "0050 元大台灣50" in out and "2330" not in out


def test_sort_by_foreign_ranks_on_the_combined_foreign_net():
    mcp, _ = _register(_StubClient(_payload19(ROW_2330, ROW_0050)))
    out = _fn(mcp, "get_twse_institutional_investors_summary")(date="20250103", sort_by="foreign")
    assert out.startswith("【114年01月03日 三大法人買賣超日報】依外資買賣超絕對值排序，單位：股（共 2 支）\n")


def test_empty_active_set_names_the_ranking():
    mcp, _ = _register(_StubClient(_payload19(ROW_0050)))
    assert _fn(mcp, "get_twse_institutional_investors_summary")(date="20250103", side="buy") == (
        "查無 20250103 三大法人合計買超的個股"
    )


def test_stock_category_drops_00_prefix_codes_locally():
    client = _StubClient(_payload19(ROW_2330, ROW_0050))
    mcp, _ = _register(client)
    out = _fn(mcp, "get_twse_institutional_investors_summary")(date="20250103", category="stock")
    assert client.calls[0][1]["params"]["selectType"] == "ALLBUT0999"  # same as the default
    assert "共 1 支" in out and "2330 台積電" in out and "0050" not in out


def test_summary_stat_not_ok_message():
    mcp, _ = _register(_StubClient(_payload19(ROW_2330, stat="FAIL")))
    assert _fn(mcp, "get_twse_institutional_investors_summary")(date="20250103") == (
        "查無 20250103 的三大法人買賣超資料，請確認該日期為交易日（非假日或週末）及 category"
    )


def test_summary_empty_flows_message():
    mcp, _ = _register(_StubClient(_payload19()))
    assert _fn(mcp, "get_twse_institutional_investors_summary")(date="20250103") == (
        "查無 20250103 的三大法人買賣超資料"
    )


def test_summary_pagination_span_and_more_footer():
    mcp, _ = _register(_StubClient(_payload19(ROW_2330, ROW_0050)))
    out = _fn(mcp, "get_twse_institutional_investors_summary")(date="20250103", limit=1)
    assert out == (
        "【114年01月03日 三大法人買賣超日報】依三大法人合計買賣超絕對值排序，單位：股（共 2 支，顯示第 1–1 名）\n"
        "\n"
        "2330 台積電 | 外資: 12,000 | 投信: 5,000 | 自營: 2,000 | 合計: 19,000\n"
        "\n"
        "... 還有 1 筆，使用 offset=1 查看更多"
    )


def test_summary_offset_past_the_end_reports_the_range():
    mcp, _ = _register(_StubClient(_payload19(ROW_2330, ROW_0050)))
    assert _fn(mcp, "get_twse_institutional_investors_summary")(date="20250103", offset=5) == (
        "offset=5 已超出範圍，20250103 三大法人合計買賣超絕對值個股共 2 筆。"
    )


# --- get_twse_institutional_investors_by_stock ---


def test_by_stock_renders_both_split_groups_and_the_dealer_split():
    mcp, _ = _register(_StubClient(_payload19(ROW_2330, ROW_0050)))
    out = _fn(mcp, "get_twse_institutional_investors_by_stock")(stock_no="2330", date="20250103")
    assert out == (
        "【114年01月03日 三大法人買賣超日報】\n"
        "股票代號：2330  股票名稱：台積電\n"
        "\n"
        "─── 外資及陸資（不含外資自營商）───\n"
        "  買進：100,000 股\n"
        "  賣出：90,000 股\n"
        "  買賣超：10,000 股\n"
        "\n"
        "─── 外資自營商 ───\n"
        "  買進：5,000 股\n"
        "  賣出：3,000 股\n"
        "  買賣超：2,000 股\n"
        "\n"
        "─── 投信 ───\n"
        "  買進：20,000 股\n"
        "  賣出：15,000 股\n"
        "  買賣超：5,000 股\n"
        "\n"
        "─── 自營商 ───\n"
        "  自行買賣 買進：8,000 股\n"
        "  自行買賣 賣出：7,000 股\n"
        "  自行買賣 買賣超：1,000 股\n"
        "  避險 買進：3,000 股\n"
        "  避險 賣出：2,000 股\n"
        "  避險 買賣超：1,000 股\n"
        "  合計買賣超：2,000 股\n"
        "\n"
        "═══ 三大法人合計買賣超 ═══\n"
        "  19,000 股"
    )


def test_by_stock_old_layout_renders_single_groups():
    row12 = ["2330", "台積電", "100,000", "90,000", "10,000",
             "20,000", "15,000", "5,000", "8,300", "6,300", "2,000", "17,000"]
    mcp, _ = _register(_StubClient(_payload12(*[row12])))
    out = _fn(mcp, "get_twse_institutional_investors_by_stock")(stock_no="2330", date="20250103")
    assert out == (
        "【20250103 三大法人買賣超日報】\n"
        "股票代號：2330  股票名稱：台積電\n"
        "\n"
        "─── 外資 ───\n"
        "  買進：100,000 股\n"
        "  賣出：90,000 股\n"
        "  買賣超：10,000 股\n"
        "\n"
        "─── 投信 ───\n"
        "  買進：20,000 股\n"
        "  賣出：15,000 股\n"
        "  買賣超：5,000 股\n"
        "\n"
        "─── 自營商 ───\n"
        "  買進：8,300 股\n"
        "  賣出：6,300 股\n"
        "  買賣超：2,000 股\n"
        "\n"
        "═══ 三大法人合計買賣超 ═══\n"
        "  17,000 股"
    )


def test_by_stock_strips_the_stock_no_and_reports_misses_with_the_label():
    mcp, _ = _register(_StubClient(_payload19(ROW_2330)))
    out = _fn(mcp, "get_twse_institutional_investors_by_stock")(stock_no=" 2330 ", date="20250103")
    assert "股票代號：2330" in out
    assert _fn(mcp, "get_twse_institutional_investors_by_stock")(stock_no="9999") == (
        "查無上市股票代號 9999 在 最新交易日 的三大法人資料（上櫃股票請用 get_otc_institutional）"
    )


def test_by_stock_stat_not_ok_and_empty_flows():
    mcp, _ = _register(_StubClient(_payload19(ROW_2330, stat="FAIL")))
    assert _fn(mcp, "get_twse_institutional_investors_by_stock")(stock_no="2330", date="20250103") == (
        "查無 20250103 的三大法人買賣超資料，請確認該日期為交易日（非假日或週末）"
    )
    mcp, _ = _register(_StubClient(_payload19()))
    assert _fn(mcp, "get_twse_institutional_investors_by_stock")(stock_no="2330", date="20250103") == (
        "查無 20250103 的三大法人買賣超資料"
    )


def test_by_stock_always_queries_all():
    client = _StubClient(_payload19(ROW_2330))
    mcp, _ = _register(client)
    _fn(mcp, "get_twse_institutional_investors_by_stock")(stock_no="2330")
    assert client.calls[0][1]["params"] == {"response": "json", "selectType": "ALL"}
