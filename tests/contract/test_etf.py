"""Contract tests for the ETF tool group (D7, nodes ``bawan.marketdata.etf-daily-nav``,
``bawan.marketdata.etf-holdings``, ``bawan.marketdata.etf-info``, ``bawan.marketdata.etf-monthly-stats``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP``; the bespoke logic and tool orchestration run against an injected
stub client (every network call in these tools goes through the client's fetch_json / fetch_data /
fetch_bytes) plus monkeypatched SITCA/TPEx helper functions, so nothing reaches the network and the
autouse ``block_network`` fixture stays green. Verifies the faithful ports of
``TWSEMCPServer/tools/etf/{daily_nav,holdings,info,monthly_stats}.py``.
"""

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.market_data import etf as etf_group
from bawan.market_data.etf import daily_nav, holdings, info, monthly_stats
from bawan.platform.registry import RegisteredTools, ToolRegistrar

ETF_TOOLS = {
    "get_etf_daily_nav",
    "get_etf_holdings",
    "get_etf_info",
    "get_etf_monthly_stats",
}


class _StubClient:
    """Offline seam: the etf tools only ever call these three client methods."""

    def __init__(self, json_payload=None, data_rows=None):
        self._json = json_payload
        self._data = data_rows or []

    def fetch_json(self, url, **kwargs):
        return self._json

    def fetch_data(self, endpoint, **kwargs):
        return self._data

    def fetch_bytes(self, url, **kwargs):
        raise AssertionError("fetch_bytes must not be reached in these offline tests")


class _CaptureRegistrar:
    """Duck-typed ``mcp`` that keeps each decorated tool function under its name."""

    def __init__(self):
        self.tools = {}

    def tool(self, fn):
        self.tools[fn.__name__] = fn
        return fn


def _tools(module, client):
    cap = _CaptureRegistrar()
    module.register_tools(cap, client)
    return cap.tools


# --- registration (group wiring + each module) ---


def test_group_registers_exactly_four():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse", "tpex", "sitca"}), registered=registered)
    etf_group.register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == ETF_TOOLS
    assert all(tags == frozenset({"twse", "tpex", "sitca"}) for tags in registered.tags.values())


def test_each_module_registers_its_tool():
    for module, name in (
        (daily_nav, "get_etf_daily_nav"),
        (holdings, "get_etf_holdings"),
        (info, "get_etf_info"),
        (monthly_stats, "get_etf_monthly_stats"),
    ):
        assert set(_tools(module, _StubClient())) == {name}


# --- etf-daily-nav: parse_all_etf (EARS: flatten per-issuer groups, numeric coercion) ---


MIS_PAYLOAD = {
    "a1": [
        {"msgArray": [
            {"a": "0050", "b": "元大說明", "c": "1000000", "d": "1000", "e": "105.5",
             "f": "105.2", "g": "0.29", "h": "105.0", "i": "20261212", "j": "133000"},
            {"a": "00878", "b": "國泰高股息", "c": "2000000", "d": "-500", "e": "25.5",
             "f": "25.0", "g": "2.0", "h": "未結出", "i": "20261212", "j": "133000"},
        ]},
        {"msgArray": [{"a": "", "b": "blank code skipped"}]},
    ]
}


def test_parse_all_etf_flattens_and_coerces():
    rows = daily_nav.parse_all_etf(MIS_PAYLOAD)
    assert len(rows) == 2  # blank-code item dropped
    r0 = rows[0]
    assert r0["code"] == "0050" and r0["name"] == "元大說明"
    assert r0["units"] == 1000000.0 and r0["change"] == 1000.0
    assert r0["prior_nav"] == 105.0 and r0["est_nav"] == 105.2
    assert r0["scale"] == 1000000.0 * 105.0  # units × prior_nav (prior present)
    r1 = rows[1]
    assert r1["prior_nav"] is None and r1["prior_nav_text"] == "未結出"
    assert r1["scale"] == 2000000.0 * 25.0  # falls back to est_nav


def test_parse_all_etf_empty():
    assert daily_nav.parse_all_etf({}) == []


def test_fmt_helper():
    assert daily_nav._fmt(None) == "-"
    assert daily_nav._fmt(1.5) == "1.50"
    assert daily_nav._fmt(1.5, signed=True) == "+1.50"
    assert daily_nav._fmt(-2.0, 0) == "-2"


def test_daily_nav_code_lookup_and_missing():
    out = _tools(daily_nav, _StubClient(json_payload=MIS_PAYLOAD))["get_etf_daily_nav"](code="0050,9999")
    assert "0050" in out and "元大說明" in out
    assert "查無" in out and "9999" in out


def test_daily_nav_leaderboard_sorts_by_premium():
    out = _tools(daily_nav, _StubClient(json_payload=MIS_PAYLOAD))["get_etf_daily_nav"](sort_by="premium", limit=2)
    assert "排行" in out
    assert out.index("00878") < out.index("0050")  # premium 2.0 > 0.29


def test_daily_nav_empty_payload_message():
    out = _tools(daily_nav, _StubClient(json_payload={"a1": []}))["get_etf_daily_nav"]()
    assert out == "目前查無 ETF 淨值揭露資料"


# --- etf-holdings: _amount / format_holdings (EARS: SITCA rowspan → ranked lines) ---


HOLD_HEADER = ["基金名稱", "名次", "標的種類", "標的代號 或 Bloomberg Isin Code", "標的名稱",
               "金額", "占基金淨資產價值 之比例(%)"]
HOLD_ROWS = [
    ["1", "股票", "2330", "台積電", "15000000000", "12.50"],
    ["2", "股票", "2317", "鴻海", "8000000000", "6.80"],
]


def test_amount_helper():
    assert holdings._amount(None) == "-"
    assert holdings._amount(15000000000) == "150.00 億元"
    assert holdings._amount(5000000) == "500 萬元"


def test_format_holdings_uses_rank_column():
    lines = holdings.format_holdings(HOLD_HEADER, HOLD_ROWS)
    assert len(lines) == 2
    assert lines[0].startswith("1. 台積電（2330）")
    assert "占淨值 12.50%" in lines[0]
    assert "150.00 億元" in lines[0]


def test_format_holdings_quarterly_sorts_by_weight():
    header = ["基金名稱", "標的種類", "標的代號 或 Bloomberg Isin Code", "標的名稱",
              "金額", "占基金淨資產價值 之比例(%)"]  # no 名次 → quarterly
    rows = [["股票", "2330", "台積電", "1000000000", "5.00"],
            ["股票", "2317", "鴻海", "2000000000", "9.00"]]
    lines = holdings.format_holdings(header, rows)
    assert lines[0].startswith("1. 鴻海")  # sorted by pct desc, rank renumbered
    assert lines[1].startswith("2. 台積電")


def _holdings_tool(monkeypatch, statement=None, by_class=None, months=None):
    monkeypatch.setattr(holdings, "holdings_months", lambda client, page: months or ["202606", "202605"])
    monkeypatch.setattr(holdings, "available_months", lambda client, page: ["202606"])
    monkeypatch.setattr(holdings, "query_rows",
                        lambda client, page, ym, code="", fund_id="": statement or [])
    monkeypatch.setattr(holdings, "holdings_by_class",
                        lambda client, page, ym, fund_class: by_class or ([], {}))
    return _tools(holdings, _StubClient())["get_etf_holdings"]


def test_holdings_success_renders_rows_and_total(monkeypatch):
    statement = [
        ["序號", "證券代號", "證券簡稱", "基金名稱", "基金統編", "類型代號", "類型"],
        ["1", "0050", "元大說明", "元大證券投資股票類基金", "F0050", "AH11", "股票"],
    ]
    by_class = (HOLD_HEADER, {"元大證券投資股票類基金": HOLD_ROWS})
    out = _holdings_tool(monkeypatch, statement=statement, by_class=by_class)(code="0050")
    assert "0050" in out and "元大證券投資股票類基金" in out
    assert "台積電（2330）" in out
    assert "合計占淨值 19.30%" in out  # 12.50 + 6.80


def test_holdings_blank_code_raises(monkeypatch):
    tool = _holdings_tool(monkeypatch)
    with pytest.raises(ToolError, match="請提供 ETF 代號"):
        tool(code="  ")


def test_holdings_invalid_period_raises(monkeypatch):
    tool = _holdings_tool(monkeypatch)
    with pytest.raises(ToolError, match="period 必須是月份"):
        tool(code="0050", period="202613")


def test_holdings_unknown_code_message(monkeypatch):
    tool = _holdings_tool(monkeypatch, statement=[["序號"]])  # <2 rows → not found
    out = tool(code="9999")
    assert "查無 ETF 代號 9999" in out


def test_holdings_column_change_raises(monkeypatch):
    statement = [
        ["序號", "證券代號", "證券簡稱", "基金名稱", "基金統編", "類型代號", "類型"],
        ["1", "0050", "元大說明", "元大證券投資股票類基金", "F0050", "AH11", "股票"],
    ]
    broken = (["基金名稱", "名次"], {})  # missing REQUIRED_COLUMNS
    tool = _holdings_tool(monkeypatch, statement=statement, by_class=broken)
    with pytest.raises(ToolError, match="欄位已變更"):
        tool(code="0050")


# --- etf-info: _fmt_ymd / sitca_info_records (EARS: ROC/AD dates, drop rows w/o 證券代號) ---


def test_fmt_ymd_converts_8_digit_and_7_digit_roc():
    assert info._fmt_ymd("20030625") == "2003-06-25"
    assert info._fmt_ymd("0920630") == "2003-06-30"  # ROC 092 = 2003
    assert info._fmt_ymd("1120101") == "2023-01-01"


def test_fmt_ymd_unescapes_and_passes_through():
    assert info._fmt_ymd("A&amp;B") == "A&B"
    assert info._fmt_ymd("abc") == "abc"
    assert info._fmt_ymd("") == ""


SITCA_HEADER = ["序號", "證券代號", "證券簡稱", "基金名稱", "經理公司", "基金成立日期",
                "分類", "追蹤指數", "是否有發行 配息級別"]
SITCA_ROW_0050 = ["1", "0050", "元大說明", "元大證券投資股票類基金", "元大投信",
                  "20030625", "股票", "市場指數", "是"]
SITCA_ROW_BAD = ["2", "-", "某基金", "某基金名稱", "某投信", "20200101", "股票", "某指數", "否"]


def test_sitca_info_records_drops_blank_codes():
    assert info.sitca_info_records([]) == []
    recs = info.sitca_info_records([SITCA_HEADER, SITCA_ROW_0050, SITCA_ROW_BAD])
    assert len(recs) == 1
    assert recs[0]["證券代號"] == "0050"


T187_ROW = {"基金代號": "0050", "基金簡稱": "元大說明", "基金類型": "股票",
            "成立日期": "0920625", "標的指數/追蹤指數名稱": "市場指數",
            "基金中文名稱": "元大證券投資股票類基金"}


def _info_tool(monkeypatch, sitca_rows=None, tpex_etfs_list=None):
    monkeypatch.setattr(info, "available_months", lambda client, page: ["202606"])
    monkeypatch.setattr(info, "query_rows", lambda client, page, ym, code="", fund_id="": sitca_rows or [])
    monkeypatch.setattr(info, "tpex_etfs", lambda client, t: tpex_etfs_list or [])
    monkeypatch.setattr(info, "tpex_etf_detail", lambda client, t, code: [])
    return _tools(info, _StubClient(data_rows=[T187_ROW]))["get_etf_info"]


def test_info_single_code_merges_sources(monkeypatch):
    out = _info_tool(monkeypatch, sitca_rows=[SITCA_HEADER, SITCA_ROW_0050])(code="0050")
    assert "【0050 元大說明 ETF 基本資料】" in out
    assert "投信投顧公會" in out and "元大投信" in out
    assert "2003-06-25" in out  # 基金成立日期 20030625 → AD
    assert "證交所基金基本資料" in out  # t187ap47_L row for 0050
    assert "櫃買中心" not in out  # tpex_etfs empty → no TPEx section


def test_info_single_code_unknown(monkeypatch):
    out = _info_tool(monkeypatch, sitca_rows=[SITCA_HEADER])(code="9999")
    assert "查無 ETF 代號 9999" in out


def test_info_list_renders_all_records(monkeypatch):
    out = _info_tool(monkeypatch, sitca_rows=[SITCA_HEADER, SITCA_ROW_0050])()
    assert "0050" in out and "元大說明" in out
    assert "元大投信" in out


def test_info_list_keyword_filter(monkeypatch):
    tool = _info_tool(monkeypatch, sitca_rows=[SITCA_HEADER, SITCA_ROW_0050])
    assert "0050" in tool(keyword="元大")
    assert "0050" not in tool(keyword="完全不符")


# --- etf-monthly-stats: records / net_flow / format_month (EARS: monthly scale & flows) ---


MONTHLY_HEADER = ["證券代號", "證券簡稱", "基金統編", "基金名稱", "類型",
                  "基金規模(台幣)", "基金規模市場占有率", "單位淨值(台幣)", "受益權單位數",
                  "自然人受益人數", "法人受益人數", "總受益人數",
                  "本月申購總金額(台幣)", "本月買回總金額(台幣)",
                  "本月定期定額扣款筆數", "本月定期定額扣款戶數", "本月定期定額扣款金額(台幣)"]
MONTHLY_ROW_0050 = ["0050", "元大說明", "F0050", "元大證券投資股票類基金", "AH11",
                    "100000000000", "15.5", "105.5", "950000000",
                    "200000", "50000", "250000",
                    "5000000000", "3000000000",
                    "80000", "40000", "2000000000"]
MONTHLY_ROW_0050_PAST = ["0050", "元大說明", "F0050", "元大證券投資股票類基金", "AH11",
                         "90000000000", "14.0", "102.0", "900000000",
                         "190000", "48000", "238000",
                         "4000000000", "2500000000",
                         "70000", "38000", "1800000000"]
MONTHLY_ROW_00878 = ["00878", "國泰高股息", "F00878", "國泰永續高股息證券投資信託基金", "AH12",
                     "50000000000", "7.8", "25.0", "2000000000",
                     "300000", "20000", "320000",
                     "1000000000", "500000000",
                     "50000", "30000", "900000000"]


def test_records_raises_on_missing_columns():
    assert monthly_stats.records([]) == []
    with pytest.raises(ValueError, match="欄位已變更"):
        monthly_stats.records([["證券代號"], ["0050"]])


def test_records_returns_dicts():
    recs = monthly_stats.records([MONTHLY_HEADER, MONTHLY_ROW_0050])
    assert len(recs) == 1
    assert recs[0]["證券代號"] == "0050"


def test_number_and_net_flow():
    r = dict(zip(MONTHLY_HEADER, MONTHLY_ROW_0050, strict=True))
    assert monthly_stats._number(r, monthly_stats.COL_SCALE) == 100000000000.0
    assert monthly_stats._number({}, monthly_stats.COL_SCALE) == 0.0  # blank → 0
    assert monthly_stats.net_flow(r) == 5000000000.0 - 3000000000.0


def test_format_month_with_and_without_prev():
    r = dict(zip(MONTHLY_HEADER, MONTHLY_ROW_0050, strict=True))
    prev = dict(zip(MONTHLY_HEADER, MONTHLY_ROW_0050_PAST, strict=True))
    line = monthly_stats.format_month("202606", r, prev)
    assert "2026-06" in line and "規模 1,000.0 億" in line
    assert "較前月 +12,000" in line  # holders 250000 - 238000
    assert "+20.0 億" in line  # net flow 2e9
    assert "較前月" not in monthly_stats.format_month("202606", r)


def _monthly_tool(monkeypatch, months=None):
    def qr(client, result_page, ym, code="", fund_id=""):
        if code:
            return ([MONTHLY_HEADER, MONTHLY_ROW_0050]
                    if (code == "0050" and ym == "202606") else [MONTHLY_HEADER])
        if fund_id:
            return [MONTHLY_HEADER, MONTHLY_ROW_0050_PAST] if ym == "202605" else [MONTHLY_HEADER]
        return [MONTHLY_HEADER, MONTHLY_ROW_0050, MONTHLY_ROW_00878]

    monkeypatch.setattr(monthly_stats, "available_months", lambda client, page: months or ["202606", "202605"])
    monkeypatch.setattr(monthly_stats, "query_rows", qr)
    return _tools(monthly_stats, _StubClient())["get_etf_monthly_stats"]


def test_monthly_stats_ranking(monkeypatch):
    out = _monthly_tool(monkeypatch)()
    assert "【ETF 規模排行】2026-06" in out
    assert out.index("0050") < out.index("00878")  # scale 1000億 > 500億
    assert "共 2 檔" in out


def test_monthly_stats_history_walks_months(monkeypatch):
    out = _monthly_tool(monkeypatch)(code="0050", months=6)
    assert "【0050 元大說明 每月統計】" in out
    assert "共 2 個月，由新到舊" in out
    assert "2026-06" in out and "2026-05" in out


def test_monthly_stats_unknown_code_message(monkeypatch):
    out = _monthly_tool(monkeypatch)(code="9999")
    assert "查無 ETF 代號 9999" in out


def test_monthly_stats_invalid_period_raises(monkeypatch):
    tool = _monthly_tool(monkeypatch)
    with pytest.raises(ToolError, match="period 必須是 YYYYMM"):
        tool(period="202613")
