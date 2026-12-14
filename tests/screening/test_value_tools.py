"""services/market_snapshot.py 與 tools/analytics/screening.py 的單元測試（不打網路）。"""
# P3c port: adapted from TWSEMCPServer/tests/unit/test_screening_unit.py
# (spec nodes bawan.screening.value-screener / bawan.screening.value-api).
# Import adaptations per bawan/p3c-porting-contract.md §1; the offline client (OfflineClient)
# and the registration helper (register_module_tools/_CapturingMCP) are local ports of
# TWSEMCPServer/tests/offline.py and tests/helpers.py per §5/R9 (bawan has neither module);
# the tool module is renamed screening -> value_tools; all test semantics/assertions verbatim.

import json

import pytest
from fastmcp.exceptions import ToolError

from bawan.market_data.services.market_snapshot import (
    StockSnapshot,
    data_date_label,
    market_snapshot,
)
from bawan.platform.api_client import TWSEAPIClient
from bawan.screening import value_tools

pytestmark = pytest.mark.offline


# Offline fixture: port of TWSEMCPServer/tests/offline.py (only the bottom-level ``_request``
# is replaced, so ``fetch_data`` / ``fetch_company_data`` / ``fetch_json`` / ``fetch_bytes`` and
# their client-side filtering/caching still run; unrouted URLs raise instead of touching network).


class _CannedResponse:
    def __init__(self, payload):
        self._payload = payload
        # JSON payload 也提供 content，讓走快取（bytes 再 json.loads）的路徑同樣可用
        self.content = payload if isinstance(payload, bytes) else json.dumps(payload, ensure_ascii=False).encode("utf-8")

    def json(self):
        return self._payload


class OfflineClient(TWSEAPIClient):
    """``routes`` 以 URL 結尾比對：可填完整 URL，或 OpenAPI 的 endpoint（如 ``/opendata/t187ap37_L``）."""

    def __init__(self, routes):
        super().__init__(request_interval=0, cache_ttl=0)
        self.routes = routes

    def _request(self, url, params=None, headers=None, timeout=None, method="GET", data=None, json_body=None,
                 session=None, expect_json=False):
        for suffix, route in self.routes.items():
            if url.endswith(suffix):
                # 動態路由的第二個參數是 request body：表單（data）或 JSON（json_body）
                body = data if data is not None else json_body
                payload = route(params or {}, body or {}) if callable(route) else route
                return _CannedResponse(payload)
        raise AssertionError(f"OfflineClient 沒有設定此 URL 的路由: {url}")


# Registration helper: port of TWSEMCPServer/tests/helpers.py's _CapturingMCP +
# register_module_tools (bawan equivalent per impl-map R9).


class _CapturingMCP:
    """Minimal stand-in for FastMCP that records the functions modules register.

    ``register_tools`` only ever needs ``.tool`` — either bare (``@mcp.tool``) or
    called with keywords (``mcp.tool(name=..., description=...)``). Capturing the
    registered callables lets tests exercise a tool end-to-end without spinning
    up a server. A failing tool raises ``ToolError`` (MCP ``isError``).
    """

    def __init__(self):
        self.tools = {}

    def tool(self, *args, **kwargs):
        if args and callable(args[0]):
            fn = args[0]
            self.tools[fn.__name__] = fn
            return fn

        name = kwargs.get("name")

        def decorator(fn):
            self.tools[name or fn.__name__] = fn
            return fn

        return decorator


def register_module_tools(module, client=None):
    """Register ``module``'s tools against a capturing MCP and return {name: fn}."""
    mcp = _CapturingMCP()
    module.register_tools(mcp, client or TWSEAPIClient.get_instance())
    return mcp.tools


QUOTE_FIELDS = ["證券代號", "證券名稱", "成交股數", "成交筆數", "成交金額", "開盤價", "最高價", "最低價", "收盤價",
                "漲跌(+/-)", "漲跌價差", "最後揭示買價", "最後揭示買量", "最後揭示賣價", "最後揭示賣量", "本益比"]
BWIBBU_FIELDS = ["證券代號", "證券名稱", "收盤價", "殖利率(%)", "股利年度", "本益比", "股價淨值比", "財報年/季"]
PE_FIELDS = ["股票代號", "公司名稱", "本益比", "每股股利", "股利年度", "殖利率(%)", "股價淨值比", "財報年/季"]
OTC_QUOTE_FIELDS = ["代號", "名稱", "收盤 ", "漲跌", "開盤 ", "最高 ", "最低", "成交股數  ", " 成交金額(元)", " 成交筆數 ",
                    "最後買價", "最後買量<br>(張數)", "最後賣價", "最後賣量<br>(張數)", "發行股數 ", "次日漲停價 ", "次日跌停價"]


def _routes(seen):
    def listed_quotes(params, _b):
        seen["listed_quotes_date"] = params.get("date")
        return {"stat": "OK", "date": params.get("date", ""), "tables": [{"title": "每日收盤行情(全部)", "fields": QUOTE_FIELDS, "data": [
            ["2330", "台積電", "1,000", "1", "1", "1", "1", "1", "2,475.00", "<p style ='color:green'>-</p>", "5.00", "", "", "", "", "28.69"],
            ["2317", "鴻海", "2,000", "1", "1", "1", "1", "1", "200.00", "<p style ='color:red'>+</p>", "2.00", "", "", "", "", ""]]}]}

    def otc_quotes(params, _b):
        seen["otc_quotes_date"] = params.get("date")
        row = ["6488", "環球晶", "945.00", "-3.00", "1", "1", "1", "9,000"] + ["0"] * 9
        if params.get("type") == "24":
            return {"tables": [{"category": "半導體類", "fields": OTC_QUOTE_FIELDS, "data": [row]}]}
        return {"tables": [{"fields": OTC_QUOTE_FIELDS, "data": [row]}]}

    def listed_members(params, _b):
        if params.get("type") == "24":
            return {"stat": "OK", "date": "20260929", "tables": [{"title": "115年09月29日 每日收盤行情(半導體業)", "fields": QUOTE_FIELDS,
                                                             "data": [["2330", "台積電"] + [""] * 14]}]}
        return listed_quotes(params, _b)

    return {
        "/afterTrading/BWIBBU_d": {"stat": "OK", "date": "20260929", "fields": BWIBBU_FIELDS, "data": [
            ["2330", "台積電", "2,475.00", "0.89", 114, "28.69", "9.98", "115/2"],
            ["2317", "鴻海", "200.00", "5.00", 114, "-", "1.20", "115/2"]]},
        "/afterTrading/MI_INDEX": listed_members,
        "/afterTrading/peQryDate": {"date": "20260929", "tables": [{"fields": PE_FIELDS, "data": [
            ["6488", "環球晶", "45.87", "7.7", 114, "0.81", "4.67", "115Q2"]]}]},
        "/afterTrading/otc": otc_quotes,
        "/opendata/t187ap03_L": [{"公司代號": "2330", "產業別": "24"}],
        "mopsfin_t187ap03_O": [{"SecuritiesCompanyCode": "6488", "SecuritiesIndustryCode": "24"}],
    }


def test_quotes_are_fetched_for_the_valuation_date():
    seen = {}
    snap, days = market_snapshot(OfflineClient(_routes(seen)))
    assert seen == {"listed_quotes_date": "20260929", "otc_quotes_date": "2026/09/29"}
    assert days == {"上市": "20260929", "上櫃": "20260929"}
    assert data_date_label(days) == "上市 20260929、上櫃 20260929"
    assert snap["2330"].change == -5.0 and snap["2317"].change == 2.0 and snap["6488"].change == -3.0
    assert snap["2317"].pe is None  # "-"＝虧損無本益比
    assert snap["2330"].change_pct == pytest.approx(-5 / 2480 * 100)


def _text(result):
    return result.content[0].text


def test_screener_pe_filter_drops_loss_makers_and_sorts_missing_last():
    fn = register_module_tools(value_tools, OfflineClient(_routes({})))["get_stock_screener"]
    result = fn(pe_max=50, sort_by="pe")
    text = _text(result)
    assert "2317" not in text and text.index("2330") < text.index("6488")
    data = result.structured_content
    assert [s["code"] for s in data["stocks"]] == ["2330", "6488"] and data["total"] == 2
    assert data["listed_date"] == data["otc_date"] == "2026-09-29"
    assert data["stocks"][0] == {
        "code": "2330", "name": "台積電", "market": "上市", "close": 2475.0, "change": -5.0,
        "change_pct": pytest.approx(-5 / 2480 * 100), "pe": 28.69, "pb": 9.98, "dividend_yield": 0.89,
        "dividend_year": "114", "fiscal": "115/2", "volume": 1000.0}
    by_yield = fn(sort_by="yield")
    assert _text(by_yield).index("2317") < _text(by_yield).index("2330")
    assert [s["code"] for s in by_yield.structured_content["stocks"]] == ["2317", "2330", "6488"]


def test_screener_pages_the_structured_rows_like_the_text():
    fn = register_module_tools(value_tools, OfflineClient(_routes({})))["get_stock_screener"]
    page = fn(sort_by="yield", limit=1, offset=1)
    assert page.structured_content["total"] == 3 and page.structured_content["offset"] == 1
    assert [s["code"] for s in page.structured_content["stocks"]] == ["2330"]
    assert "2330" in _text(page) and "2317" not in _text(page)
    past_end = fn(offset=5)
    assert past_end.structured_content["stocks"] == [] and "offset=5 已超出範圍" in _text(past_end)
    none = fn(pe_min=1000)
    assert none.structured_content["total"] == 0 and "查無符合條件" in _text(none)


def test_screener_same_industry_uses_members_of_both_markets():
    fn = register_module_tools(value_tools, OfflineClient(_routes({})))["get_stock_screener"]
    result = fn(same_industry_as="2330")
    text = _text(result)
    assert "產業 24 半導體業" in text and "2330" in text and "6488" in text and "2317" not in text
    assert (result.structured_content["industry"], result.structured_content["industry_name"]) == ("24", "半導體業")


def test_screener_unknown_same_industry_stock_is_an_error():
    fn = register_module_tools(value_tools, OfflineClient(_routes({})))["get_stock_screener"]
    with pytest.raises(ToolError, match="查無 9999 的產業別"):
        fn(same_industry_as="9999")


def test_peers_report_median_rank_and_always_show_target():
    fn = register_module_tools(value_tools, OfflineClient(_routes({})))["get_industry_peers"]
    result = fn("6488", limit=1)
    text = _text(result)
    assert "上市+上櫃共 2 家" in text
    assert "本益比由低到高 2/2" in text and "▶ 6488" in text
    assert "中位數：本益比 37.28" in text
    data = result.structured_content
    assert data["peer_count"] == 2 and data["median_pe"] == pytest.approx(37.28)
    assert data["pe_rank"] == {"position": 2, "of": 2} and data["pb_rank"] == {"position": 1, "of": 2}
    assert [s["code"] for s in data["peers"]] == ["2330", "6488"] and data["not_shown"] == 1


def test_peers_of_an_unknown_stock_is_an_error():
    fn = register_module_tools(value_tools, OfflineClient(_routes({})))["get_industry_peers"]
    with pytest.raises(ToolError, match="查無 9999 的產業別"):
        fn("9999")


def test_sort_rows_puts_missing_values_last():
    rows = [StockSnapshot("a", "", "上市", pe=None), StockSnapshot("b", "", "上市", pe=5.0)]
    assert [s.code for s in value_tools.sort_rows(rows, "pe")] == ["b", "a"]
