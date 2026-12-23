"""Contract tests for the OTC (TPEx) ex-rights / dividend calculation tool (D5,
node ``bawan.marketdata.otc-exright``).

Offline: registration is inspected through a real ``ToolRegistrar`` over ``FastMCP``;
rendering is driven against a monkeypatched ``otc_exright_results`` source gateway. Verifies
the faithful port of ``TWSEMCPServer/tools/otc/exright.py``.
"""

import asyncio
from datetime import date
from decimal import Decimal

from fastmcp import FastMCP

from bawan.market_data.otc import exright
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.tpex.ex_daily_q import OtcExRightReport, OtcExRightResult

TOOL_NAMES = {"get_otc_exright"}


class _StubClient:
    pass


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse", "tpex"}), registered=registered)
    exright.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def _result(**kw):
    base = {"day": date(2026, 12, 31), "code": "6561", "name": "是方",
            "close_before": Decimal("392.50"), "reference": Decimal("385.90"),
            "rights": Decimal("0.000000"), "dividend": Decimal("6.600000"),
            "kind": "除息", "limit_up": Decimal("424.00"), "limit_down": Decimal("347.50"),
            "opening_reference": Decimal("386.00"), "cash_dividend": Decimal("6.60000000"),
            "stock_dividend": Decimal("0"), "cash_capital_shares": 0, "cash_capital_price": None}
    base.update(kw)
    return OtcExRightResult(**base)


def test_registers_exactly_one_tool():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"twse", "tpex"}) for tags in registered.tags.values())
    assert registered.structured == set()


def test_default_dates_are_none(monkeypatch):
    seen = {}

    def fake(client, start, end):
        seen["start"], seen["end"] = start, end
        return OtcExRightReport(stat="ok", period="", results=[])

    monkeypatch.setattr(exright, "otc_exright_results", fake)
    mcp, _ = _register(_StubClient())
    _fn(mcp, "get_otc_exright")()
    assert seen == {"start": None, "end": None}


def test_date_range_is_parsed(monkeypatch):
    seen = {}

    def fake(client, start, end):
        seen["start"], seen["end"] = start, end
        return OtcExRightReport(stat="ok", period="", results=[])

    monkeypatch.setattr(exright, "otc_exright_results", fake)
    mcp, _ = _register(_StubClient())
    _fn(mcp, "get_otc_exright")(start_date="20260101", end_date="20260131")
    assert seen == {"start": date(2026, 1, 1), "end": date(2026, 1, 31)}


def test_empty_period_uses_placeholder(monkeypatch):
    monkeypatch.setattr(exright, "otc_exright_results",
                        lambda client, start, end: OtcExRightReport(stat="ok", period="", results=[]))
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_exright")() == "查無 指定期間 的上櫃除權息資料"


def test_no_results_names_the_period(monkeypatch):
    monkeypatch.setattr(exright, "otc_exright_results",
                        lambda client, start, end: OtcExRightReport(stat="ok", period="20261231~20270101",
                                                                    results=[]))
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_exright")() == "查無 20261231～20270101 的上櫃除權息資料"


def test_renders_one_line_per_result(monkeypatch):
    report = OtcExRightReport(stat="ok", period="20261231", results=[_result()])
    monkeypatch.setattr(exright, "otc_exright_results", lambda client, start, end: report)
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_exright")() == (
        "共有 1 筆 20261231 上櫃除權除息計算結果：\n"
        "\n"
        "115/12/31 | 6561 是方 | 除息 | 前收:392.50 參考價:385.90（權值 0.000000 息值 6.600000）| "
        "現金股利:6.60000000 每仟股配股:0 | 漲停:424.00 跌停:347.50 開始交易基準價:386.00\n"
    )


def test_capital_increase_appends_subscription(monkeypatch):
    report = OtcExRightReport(stat="ok", period="20261231",
                              results=[_result(cash_capital_shares=1000000, cash_capital_price=Decimal("10"))])
    monkeypatch.setattr(exright, "otc_exright_results", lambda client, start, end: report)
    mcp, _ = _register(_StubClient())
    out = _fn(mcp, "get_otc_exright")()
    assert out.endswith("開始交易基準價:386.00 | 現增:1000000股@10\n")


def test_stock_no_not_present_uses_no_matching_data_message(monkeypatch):
    report = OtcExRightReport(stat="ok", period="20261231", results=[_result()])
    monkeypatch.setattr(exright, "otc_exright_results", lambda client, start, end: report)
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_exright")(stock_no="9999") == "查無符合條件的 20261231 上櫃除權除息計算結果。"
