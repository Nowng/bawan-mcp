"""Contract tests for the TAIFEX daily market report tools (bawan.derivatives.taifex.daily_market_report).

Pins the reference behaviour of TWSEMCPServer/tools/taifex/daily_market_report.py: the
download-page POST form, the exact rendered rows, the spread filter, the stock-code expansion,
and the 查無 / ToolError messages.
"""

import asyncio
import csv
import io

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.derivatives.taifex import daily_market_report
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.taifex.daily_report import FUT_DATA_DOWN_URL, OPT_DATA_DOWN_URL
from bawan.sources.taifex.daily_report import FUTURES_FIELDS, OPTIONS_FIELDS
from bawan.sources.taifex.helpers import TAIFEX_CACHE_TTL, TAIFEX_HEADERS

TOOL_NAMES = {"get_daily_futures_market_report", "get_daily_options_market_report"}

FUT_ROW = ("2026/01/05", "TX", "202601", "22935", "23108", "22905", "22977",
           "62488", "22977", "71366", "22976", "22980", "一般", "134", "0.59%")
MTX_ROW = ("2026/01/05", "MTX", "202601", "7000", "7010", "6990", "7005",
           "100", "7005", "500", "7004", "7006", "一般", "5", "0.07%")
SPREAD_NO_TRADE = ("2026/01/05", "TX", "202601/202602", "-", "-", "-", "-",
                   "-", "-", "-", "-", "-", "一般", "-", "-")
SPREAD_TRADED = ("2026/01/05", "TX", "202601/202603", "10", "11", "9", "10",
                 "20", "10", "5", "9", "11", "一般", "1", "1.00%")

OPT_R1 = ("2026/01/05", "TXO", "202601", "150", "160", "148", "158",
          "500", "158", "12345", "157", "159", "一般", "20500.0000", "買權")
OPT_R2 = ("2026/01/05", "TXO", "202601", "100", "110", "98", "105",
          "300", "105", "8000", "104", "106", "一般", "20000.0000", "賣權")
OPT_R3 = ("2026/01/05", "TXO", "202602", "1", "2", "1", "1",
          "-", "-", "-", "-", "-", "一般", "21000.0000", "買權")
TEO_ROW = ("2026/01/05", "TEO", "202601", "1", "2", "1", "1",
           "10", "1", "5", "1", "2", "一般", "5000.0000", "買權")


def _csv(header, rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return buf.getvalue().encode("cp950")


class _StubClient:
    """Serves download-page CSVs by URL (filtered by commodity_id) and openapi JSON."""

    def __init__(self, futures_rows=(), option_rows=(), json_rows=None):
        self._futures_rows = list(futures_rows)
        self._option_rows = list(option_rows)
        self._json_rows = json_rows if json_rows is not None else []
        self.byte_calls = []
        self.json_calls = []

    def fetch_bytes(self, url, **kwargs):
        self.byte_calls.append((url, kwargs))
        if url == FUT_DATA_DOWN_URL:
            header, rows = FUTURES_FIELDS, self._futures_rows
        else:
            header, rows = OPTIONS_FIELDS, self._option_rows
        wanted = (kwargs.get("data") or {}).get("commodity_id", "")
        if wanted and wanted != "all":
            rows = [r for r in rows if r[1] == wanted]
        if not rows:
            return b"<html>no data</html>"
        return _csv(header, rows)

    def fetch_json(self, url, **kwargs):
        self.json_calls.append((url, kwargs))
        return self._json_rows


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"taifex"}), registered=registered)
    daily_market_report.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def test_registers_both_tools_with_the_taifex_tag():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"taifex"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- futures daily report ---


def test_futures_report_posts_the_download_form_and_renders_one_row():
    client = _StubClient(futures_rows=[FUT_ROW])
    mcp, _ = _register(client)
    out = _fn(mcp, "get_daily_futures_market_report")(start_date="20260105", end_date="20260105")
    assert client.byte_calls == [(FUT_DATA_DOWN_URL, {
        "method": "POST",
        "headers": TAIFEX_HEADERS,
        "data": {"queryStartDate": "2026/01/05", "queryEndDate": "2026/01/05",
                 "down_type": "1", "commodity_id": "TX", "commodity_id2": ""},
        "cache_ttl": TAIFEX_CACHE_TTL,
    })]
    assert out == (
        "【期貨每日交易行情】TX | 20260105（共 1 筆）\n"
        "\n"
        "2026/01/05 | 202601 | 一般 | 開:22935 高:23108 低:22905 收:22977 | "
        "漲跌:134(0.59%) | 量:62488 | 結算:22977 | 未平倉:71366 | 最佳買/賣:22976/22980"
    )


def test_futures_report_drops_spread_months_without_trades():
    mcp, _ = _register(_StubClient(futures_rows=[FUT_ROW, SPREAD_NO_TRADE, SPREAD_TRADED]))
    out = _fn(mcp, "get_daily_futures_market_report")(start_date="20260105", end_date="20260105")
    assert "（共 2 筆）" in out
    assert "202601/202602" not in out
    assert "202601/202603" in out


def test_futures_report_no_data_message_names_the_period():
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_daily_futures_market_report")(start_date="20260105", end_date="20260105") == (
        "查無契約 TX 在 20260105 的行情資料，請確認契約代碼（留空 contract 可列出可用代碼）"
    )


def test_futures_report_rejects_spans_longer_than_a_month():
    mcp, _ = _register(_StubClient())
    with pytest.raises(ToolError) as exc:
        _fn(mcp, "get_daily_futures_market_report")(start_date="20260105", end_date="20260305")
    assert "查詢區間不可超過 31 天（收到 59 天）" in str(exc.value)


def test_empty_contract_lists_available_futures_codes():
    mcp, _ = _register(_StubClient(futures_rows=[FUT_ROW, MTX_ROW]))
    out = _fn(mcp, "get_daily_futures_market_report")(contract="", start_date="20260105", end_date="20260105")
    assert out == "20260105 可用期貨契約代碼（共 2 種）：\nMTX、TX"


def test_stock_code_expands_to_its_futures_contracts():
    cdf_row = ("2026/01/05", "CDF", "202601", "50", "51", "49", "50",
               "1000", "50", "2000", "49", "51", "一般", "1", "2.00%")
    qff_row = ("2026/01/05", "QFF", "202601", "5", "5.1", "4.9", "5",
               "100", "5", "200", "4.9", "5.1", "一般", "0.1", "2.00%")
    client = _StubClient(futures_rows=[cdf_row, qff_row], json_rows=[
        {"Contract": "CDF", "StockName": "台積電", "StockCode": "2330"},
        {"Contract": "QFF", "StockName": "台積電", "StockCode": "2330"},
        {"Contract": "TXF", "StockName": "其他", "StockCode": "2317"},
    ])
    mcp, _ = _register(client)
    out = _fn(mcp, "get_daily_futures_market_report")(contract="2330", start_date="20260105", end_date="20260105")
    assert out.startswith("【期貨每日交易行情】2330 台積電 股票期貨（CDF、QFF） | 20260105（共 2 筆）\n")
    assert "2026/01/05 | CDF 202601 | 一般 |" in out
    assert "2026/01/05 | QFF 202601 | 一般 |" in out
    assert client.json_calls[0][0].endswith("/SSFLists")


def test_unknown_stock_code_has_its_own_message():
    mcp, _ = _register(_StubClient(json_rows=[]))
    assert _fn(mcp, "get_daily_futures_market_report")(contract="9999") == (
        "9999 沒有股票期貨（股票期貨標的清單中查無此代號）"
    )


# --- options daily report ---


def test_options_report_lists_traded_rows_by_volume_with_available_months():
    mcp, _ = _register(_StubClient(option_rows=[OPT_R1, OPT_R2, OPT_R3]))
    out = _fn(mcp, "get_daily_options_market_report")(start_date="20260105", end_date="20260105")
    assert out == (
        "【選擇權每日交易行情】TXO | 20260105（有成交共 2 筆，每日依成交量取前 30 筆）\n"
        "可用到期月份：202601、202602（指定 contract_month 可查完整履約價序列）\n"
        "\n"
        "2026/01/05 | 202601 買權 履約:20500.0000 | 一般 | 開:150 高:160 低:148 收:158 | "
        "量:500 | 結算:158 | 未平倉:12345 | 最佳買/賣:157/159\n"
        "2026/01/05 | 202601 賣權 履約:20000.0000 | 一般 | 開:100 高:110 低:98 收:105 | "
        "量:300 | 結算:105 | 未平倉:8000 | 最佳買/賣:104/106"
    )


def test_options_limit_caps_rows_per_day():
    mcp, _ = _register(_StubClient(option_rows=[OPT_R1, OPT_R2]))
    out = _fn(mcp, "get_daily_options_market_report")(start_date="20260105", end_date="20260105", limit=1)
    assert "每日依成交量取前 1 筆" in out
    assert "買權 履約:20500.0000" in out and "賣權" not in out


def test_options_call_put_filter_keeps_only_one_side():
    mcp, _ = _register(_StubClient(option_rows=[OPT_R1, OPT_R2, OPT_R3]))
    out = _fn(mcp, "get_daily_options_market_report")(start_date="20260105", end_date="20260105", call_put="買權")
    assert "（有成交共 1 筆" in out
    assert "買權 履約:20500.0000" in out and "賣權" not in out


def test_options_contract_month_lists_the_full_strike_sequence():
    mcp, _ = _register(_StubClient(option_rows=[OPT_R1, OPT_R2, OPT_R3]))
    out = _fn(mcp, "get_daily_options_market_report")(start_date="20260105", end_date="20260105",
                                                      contract_month="202601")
    assert out.startswith("【選擇權每日交易行情】TXO 202601 | 20260105（共 2 筆）\n")
    assert "買權 履約:20500.0000" in out and "賣權 履約:20000.0000" in out


def test_options_unknown_month_lists_available_months():
    mcp, _ = _register(_StubClient(option_rows=[OPT_R1, OPT_R3]))
    assert _fn(mcp, "get_daily_options_market_report")(start_date="20260105", end_date="20260105",
                                                       contract_month="209912") == (
        "查無 TXO 到期月份 209912 在 20260105 的資料。可用到期月份：202601、202602"
    )


def test_options_no_data_message_names_the_period():
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_daily_options_market_report")(start_date="20260105", end_date="20260105") == (
        "查無契約 TXO 在 20260105 的選擇權行情資料，請確認契約代碼（留空 contract 可列出可用代碼）"
    )


def test_empty_contract_lists_available_options_codes():
    mcp, _ = _register(_StubClient(option_rows=[OPT_R1, TEO_ROW]))
    out = _fn(mcp, "get_daily_options_market_report")(contract="", start_date="20260105", end_date="20260105")
    assert out == "20260105 可用選擇權契約代碼（共 2 種）：\nTEO、TXO"