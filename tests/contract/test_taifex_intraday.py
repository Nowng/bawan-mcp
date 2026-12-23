"""Contract tests for the TAIFEX futures intraday tool (bawan.derivatives.taifex.intraday).

Pins the reference behaviour of TWSEMCPServer/tools/taifex/intraday.py: the session
boundary, bar bucketing (incl. the closing-auction rule and night bars), the summary
and busiest-time lines, and the tool's rendering / 查無 / ToolError messages. The tick
source functions (trading_days / trades / products) are stubbed via monkeypatch.
"""

import asyncio

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.derivatives.taifex import intraday
from bawan.derivatives.taifex.intraday import (
    _contracts,
    build_bars,
    format_session,
    session_of,
    summarize,
)
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.taifex.ticks import Trade

DAYS = ["20260105", "20260102", "20251231"]

# 09:00 / 09:03 / 13:45 closing-auction trades, all day session, month 202601.
DAY_TICKS = [
    Trade("20260105", "202601", 90000, 23000.0, 2),
    Trade("20260105", "202601", 90300, 23100.0, 4),
    Trade("20260105", "202601", 134500, 23050.0, 4),
]

SUMMARY = ("開 23000（09:00:00）｜高 23100（09:03:00）｜低 23000（09:00:00）｜"
           "收 23050（13:45:00）｜振幅 100 點（0.43%）｜均價 23,060.0｜成交 5 口、3 筆")


class _StubClient:
    """Only the openapi JSON path is used (stock-futures lookup); ticks are monkeypatched."""

    def __init__(self, json_rows=None):
        self._json_rows = json_rows if json_rows is not None else []
        self.json_calls = []

    def fetch_json(self, url, **kwargs):
        self.json_calls.append((url, kwargs))
        return self._json_rows


def _tool(monkeypatch, tick_map, days=None, products_list=None, json_rows=None):
    monkeypatch.setattr(intraday, "trading_days", lambda client: days if days is not None else DAYS)
    monkeypatch.setattr(intraday, "trades", lambda client, day, contract: tick_map.get((day, contract), []))
    monkeypatch.setattr(intraday, "products",
                        lambda client, day: products_list if products_list is not None else ["TX", "MTX"])
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"taifex"}), registered=registered)
    client = _StubClient(json_rows)
    intraday.register_tools(registrar, client=client)
    return mcp, registered, client


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def test_registers_the_intraday_tool_with_the_taifex_tag(monkeypatch):
    mcp, registered, _ = _tool(monkeypatch, {})
    assert set(registered.tags) == {"get_futures_intraday"}
    assert registered.tags["get_futures_intraday"] == frozenset({"taifex"})
    assert registered.structured == set()


# --- pure helpers ---


def test_session_of_splits_at_the_day_session_boundaries():
    assert session_of(84500) == "day"     # 08:45 opening
    assert session_of(90000) == "day"
    assert session_of(134500) == "day"    # 13:45 closing auction is still 日盤
    assert session_of(150000) == "night"  # 15:00 night opening
    assert session_of(30000) == "night"   # after midnight


def test_contracts_halves_both_sided_volume():
    assert _contracts(2) == "1"
    assert _contracts(10) == "5"
    assert _contracts(1234) == "617"


def test_build_bars_buckets_by_interval_and_closes_the_last_bar_with_the_auction():
    bars = build_bars(DAY_TICKS, 5, intraday.DAY_START, intraday.DAY_END)
    assert len(bars) == 2
    first, second = bars
    assert (first["date"], first["minute"]) == ("20260105", 540)  # 09:00 bucket
    assert (first["open"], first["high"], first["low"], first["close"], first["volume"]) == (
        23000.0, 23100.0, 23000.0, 23100.0, 6)
    assert (second["minute"], second["open"], second["close"], second["volume"]) == (820, 23050.0, 23050.0, 4)


def test_night_bars_after_midnight_keep_their_trade_date():
    ticks = [Trade("20260106", "202601", 150000, 23000.0, 2),
             Trade("20260106", "202601", 30000, 23100.0, 2)]
    bars = build_bars(ticks, 5, intraday.NIGHT_START, intraday.NIGHT_END)
    assert [b["minute"] for b in bars] == [900, 180]  # 15:00 and 03:00 buckets
    assert all(b["date"] == "20260106" for b in bars)


def test_summarize_reports_range_vwap_and_contract_count():
    assert summarize(DAY_TICKS) == SUMMARY


def test_format_session_renders_header_summary_busiest_and_bars():
    lines = format_session("日盤", DAY_TICKS, 5, intraday.DAY_START, intraday.DAY_END)
    assert lines == [
        "▍日盤",
        SUMMARY,
        "成交最集中: 09:00（3 口）、13:40（2 口）",
        "\n5 分K（共 2 根）：",
        "09:00 | 開 23000 高 23100 低 23000 收 23100 | 量 3 口",
        "13:40 | 開 23050 高 23050 低 23050 收 23050 | 量 2 口 | -50",
    ]


# --- tool ---


def test_intraday_renders_the_day_session_report(monkeypatch):
    mcp, _, _ = _tool(monkeypatch, {("20260105", "TX"): DAY_TICKS})
    out = _fn(mcp, "get_futures_intraday")(contract="TX", date="20260105", interval=5,
                                           session="day", month="")
    assert out == (
        "【TX 202601 盤中走勢】交易日 2026-01-05｜日盤｜5 分K\n"
        "（成交口數＝買賣雙邊合計÷2；不含價差單拆出的單腿成交，日盤會比每日行情的成交量少約一成）\n"
        "\n"
        "▍日盤\n"
        "開 23000（09:00:00）｜高 23100（09:03:00）｜低 23000（09:00:00）｜收 23050（13:45:00）｜"
        "振幅 100 點（0.43%）｜均價 23,060.0｜成交 5 口、3 筆\n"
        "成交最集中: 09:00（3 口）、13:40（2 口）\n"
        "\n"
        "5 分K（共 2 根）：\n"
        "09:00 | 開 23000 高 23100 低 23000 收 23100 | 量 3 口\n"
        "13:40 | 開 23050 高 23050 低 23050 收 23050 | 量 2 口 | -50"
    )


def test_intraday_rejects_a_date_outside_the_last_30_days(monkeypatch):
    mcp, _, _ = _tool(monkeypatch, {("20260105", "TX"): DAY_TICKS})
    with pytest.raises(ToolError) as exc:
        _fn(mcp, "get_futures_intraday")(contract="TX", date="20260199")
    assert str(exc.value) == (
        "只能查最近 30 個交易日：20251231～20260105（20260199 不在範圍內或非交易日）"
    )


def test_empty_contract_lists_the_days_product_codes(monkeypatch):
    mcp, _, _ = _tool(monkeypatch, {("20260105", "TX"): DAY_TICKS})
    assert _fn(mcp, "get_futures_intraday")(contract="", date="20260105") == (
        "20260105 有成交的期貨商品代號（共 2 種）：\nTX、MTX"
    )


def test_without_a_date_the_latest_day_with_a_regular_session_wins(monkeypatch):
    # 20260106 only has night trades so far; 20260105 already has its day session.
    night_only = [Trade("20260106", "202601", 150000, 23000.0, 2)]
    mcp, _, _ = _tool(monkeypatch,
                      {("20260106", "TX"): night_only, ("20260105", "TX"): DAY_TICKS},
                      days=["20260106", "20260105", "20251231"])
    out = _fn(mcp, "get_futures_intraday")(contract="TX")
    assert "交易日 2026-01-05" in out
    assert "2026-01-06" not in out


def test_stock_code_picks_the_most_traded_contract_and_notes_the_others(monkeypatch):
    qff_ticks = [Trade("20260105", "202601", 90000, 5.0, 2)]
    mcp, _, client = _tool(
        monkeypatch,
        {("20260105", "CDF"): DAY_TICKS, ("20260105", "QFF"): qff_ticks},
        json_rows=[
            {"Contract": "CDF", "StockName": "台積電", "StockCode": "2330"},
            {"Contract": "QFF", "StockName": "台積電", "StockCode": "2330"},
        ])
    out = _fn(mcp, "get_futures_intraday")(contract="2330", date="20260105")
    assert "【CDF 202601 盤中走勢】交易日 2026-01-05｜日盤｜5 分K（2330 台積電 的股票期貨；另有 QFF）" in out
    assert client.json_calls[0][0].endswith("/SSFLists")


def test_unknown_stock_code_has_its_own_message(monkeypatch):
    mcp, _, _ = _tool(monkeypatch, {}, json_rows=[])
    assert _fn(mcp, "get_futures_intraday")(contract="2330", date="20260105") == "2330 沒有股票期貨"


def test_day_without_ticks_says_so(monkeypatch):
    mcp, _, _ = _tool(monkeypatch, {})
    assert _fn(mcp, "get_futures_intraday")(contract="TX", date="20260105") == (
        "20260105 查無 TX 的成交資料（留空 contract 可列出當日商品代號）"
    )


def test_session_all_marks_an_empty_night_section(monkeypatch):
    mcp, _, _ = _tool(monkeypatch, {("20260105", "TX"): DAY_TICKS})
    out = _fn(mcp, "get_futures_intraday")(contract="TX", date="20260105", session="all")
    assert "▍夜盤：無成交" in out
    assert "▍日盤" in out


def test_unknown_month_says_so(monkeypatch):
    mcp, _, _ = _tool(monkeypatch, {("20260105", "TX"): DAY_TICKS})
    assert _fn(mcp, "get_futures_intraday")(contract="TX", date="20260105", month="209912") == (
        "20260105 查無 TX 209912 的成交資料"
    )
