"""Contract tests for the MOPS monthly-revenue tool (D6, node
``bawan.marketdata.mops-monthly-revenue-tools``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP``; the pure month math and the render path run the registered
tool function against canned ``MonthlyRevenue`` objects (the B6 gateway ``monthly_revenue`` is
patched at the tool module's boundary, the same seam the ported tool calls it through). Verifies
the faithful port of ``TWSEMCPServer/tools/mops/monthly_revenue.py``.
"""

import asyncio

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.market_data.mops import monthly_revenue
from bawan.market_data.mops.monthly_revenue import (
    MAX_MONTHS,
    format_month,
    parse_month_range,
    previous_month,
)
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.mops.monthly_revenue import MonthlyRevenue, RevenueItem


TOOL_NAMES = {"get_company_monthly_revenue"}
MONTH_FORMAT_ERROR = '月份格式錯誤，請使用 YYYYMM（西元），例如 "202601"'


class _StubClient:
    pass


def _register():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"mops"}), registered=registered)
    monthly_revenue.register_tools(registrar, client=_StubClient())
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def _rev(year, month, value):
    return MonthlyRevenue(name="台積電", period=(year, month),
                          items=[RevenueItem("本月", value)])


def _patch_gateway(monkeypatch, by_ym, calls=None, latest=None):
    def fake_monthly_revenue(client, code, year=None, month=None):
        if calls is not None:
            calls.append((code, year, month))
        if year is None:
            return latest
        return by_ym.get((year, month))

    monkeypatch.setattr(monthly_revenue, "monthly_revenue", fake_monthly_revenue)


# --- registration ---


def test_registers_exactly_one_tool():
    _, registered = _register()
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"mops"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- parse_month_range ---


def test_max_months_constant():
    assert MAX_MONTHS == 12


@pytest.mark.parametrize(("start", "end", "expected"), [
    ("202601", "202603", [(2026, 1), (2026, 2), (2026, 3)]),
    ("202601", "202601", [(2026, 1)]),
    ("202511", "202602", [(2025, 11), (2025, 12), (2026, 1), (2026, 2)]),
    ("202501", "202512", [(2025, m) for m in range(1, 13)]),
])
def test_parse_month_range_expands(start, end, expected):
    assert parse_month_range(start, end) == expected


@pytest.mark.parametrize(("start", "end", "expected"), [
    ("202601", "202512", "起始月份不可晚於結束月份"),
    ("202501", "202602", "查詢區間最多 12 個月（目前 14 個月），請縮小範圍"),
    ("2026", "202601", MONTH_FORMAT_ERROR),
    ("202601", "20261", MONTH_FORMAT_ERROR),
    ("202613", "202613", MONTH_FORMAT_ERROR),
    ("abc123", "202601", MONTH_FORMAT_ERROR),
])
def test_parse_month_range_errors(start, end, expected):
    assert parse_month_range(start, end) == expected


# --- previous_month ---


@pytest.mark.parametrize(("ym", "expected"), [
    ((2026, 1), (2025, 12)),
    ((2026, 5), (2026, 4)),
    ((2025, 12), (2025, 11)),
])
def test_previous_month(ym, expected):
    assert previous_month(*ym) == expected


# --- format_month ---


def test_format_month_without_revenue():
    assert format_month("2026-01", None, None) == "2026-01: 尚未公告或查無資料"
    empty = MonthlyRevenue(name="台積電", period=(2026, 1), items=[])
    assert format_month("2026-01", empty, None) == "2026-01: 尚未公告或查無資料"


def test_format_month_without_prev_has_no_mom():
    rev = MonthlyRevenue(name="台積電", period=(2026, 1),
                         items=[RevenueItem("本月", "110"), RevenueItem("去年同月", "100")])
    assert format_month("2026-01", rev, None) == "2026-01 | 本月:110 | 去年同月:100"


def test_format_month_inserts_mom_after_current_month():
    rev = MonthlyRevenue(name="台積電", period=(2026, 1),
                         items=[RevenueItem("本月", "110"), RevenueItem("去年同月", "100")])
    prev = MonthlyRevenue(name="台積電", period=(2025, 12), items=[RevenueItem("本月", "100")])
    assert format_month("2026-01", rev, prev) == "2026-01 | 本月:110 | 月增率:10.00 | 去年同月:100"


def test_format_month_mom_rounds_to_two_decimals():
    rev = _rev(2026, 1, "110")
    prev = _rev(2025, 12, "97")
    assert "月增率:13.40" in format_month("2026-01", rev, prev)


def test_format_month_zero_prev_has_no_mom():
    rev = _rev(2026, 1, "110")
    prev = _rev(2025, 12, "0")
    assert "月增率" not in format_month("2026-01", rev, prev)


def test_format_month_empty_value_renders_dash():
    rev = MonthlyRevenue(name="台積電", period=(2026, 1),
                         items=[RevenueItem("本月", ""), RevenueItem("去年同月", "100")])
    assert format_month("2026-01", rev, None) == "2026-01 | 本月:- | 去年同月:100"


# --- tool: latest mode ---


def test_latest_mode_fetches_previous_month_for_mom(monkeypatch):
    mcp, _ = _register()
    calls = []
    latest = _rev(2026, 1, "110")
    prev = _rev(2025, 12, "100")
    _patch_gateway(monkeypatch, {(2025, 12): prev}, calls, latest=latest)
    out = _fn(mcp, "get_company_monthly_revenue")(code="2330")
    assert calls == [("2330", None, None), ("2330", 2025, 12)]
    assert out == (
        "【台積電(2330) 月營收 2025-12～2026-01】（單位：新台幣仟元；百分比為 %）\n"
        "2025-12 | 本月:100\n"
        "2026-01 | 本月:110 | 月增率:10.00"
    )


@pytest.mark.parametrize("latest", [None, MonthlyRevenue(name="台積電", period=None, items=[])])
def test_latest_mode_no_data(monkeypatch, latest):
    mcp, _ = _register()
    _patch_gateway(monkeypatch, {}, latest=latest)
    out = _fn(mcp, "get_company_monthly_revenue")(code="2330")
    assert out == "查無 2330 的月營收資料（代號可能有誤）"


def test_latest_mode_name_falls_back_to_code(monkeypatch):
    mcp, _ = _register()
    latest = MonthlyRevenue(name="", period=(2026, 1), items=[RevenueItem("本月", "110")])
    prev = MonthlyRevenue(name="", period=(2025, 12), items=[RevenueItem("本月", "100")])
    _patch_gateway(monkeypatch, {(2025, 12): prev}, latest=latest)
    out = _fn(mcp, "get_company_monthly_revenue")(code="2330")
    assert out.startswith("【2330(2330) 月營收 2025-12～2026-01】")


# --- tool: range mode ---


def test_range_mode_fetches_month_before_span_start(monkeypatch):
    mcp, _ = _register()
    calls = []
    by_ym = {(2025, 12): _rev(2025, 12, "100"),
             (2026, 1): _rev(2026, 1, "110"),
             (2026, 2): _rev(2026, 2, "121")}
    _patch_gateway(monkeypatch, by_ym, calls)
    out = _fn(mcp, "get_company_monthly_revenue")(code="2330", start_month="202601", end_month="202602")
    assert calls == [("2330", 2025, 12), ("2330", 2026, 1), ("2330", 2026, 2)]
    assert out == (
        "【台積電(2330) 月營收 2026-01～2026-02】（單位：新台幣仟元；百分比為 %）\n"
        "2026-01 | 本月:110 | 月增率:10.00\n"
        "2026-02 | 本月:121 | 月增率:10.00"
    )


def test_range_mode_single_month(monkeypatch):
    mcp, _ = _register()
    calls = []
    by_ym = {(2025, 12): _rev(2025, 12, "100"), (2026, 1): _rev(2026, 1, "110")}
    _patch_gateway(monkeypatch, by_ym, calls)
    out = _fn(mcp, "get_company_monthly_revenue")(code="2330", start_month="202601")
    assert calls == [("2330", 2025, 12), ("2330", 2026, 1)]
    assert "【台積電(2330) 月營收 2026-01～2026-01】" in out


@pytest.mark.parametrize(("start", "end", "expected"), [
    ("2026", "202601", MONTH_FORMAT_ERROR),
    ("202602", "202601", "起始月份不可晚於結束月份"),
    ("202501", "202602", "查詢區間最多 12 個月（目前 14 個月），請縮小範圍"),
])
def test_range_mode_invalid_span_raises_tool_error(monkeypatch, start, end, expected):
    mcp, _ = _register()
    calls = []
    _patch_gateway(monkeypatch, {}, calls)
    with pytest.raises(ToolError) as exc:
        _fn(mcp, "get_company_monthly_revenue")(code="2330", start_month=start, end_month=end)
    assert str(exc.value) == expected
    assert calls == []
