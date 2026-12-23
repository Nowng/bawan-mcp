"""Contract tests for the OTC (TPEx) valuation-ratio and foreign-holding tools (D5,
node ``bawan.marketdata.otc-valuation-holdings``).

Offline: registration is inspected through a real ``ToolRegistrar`` over ``FastMCP``; rendering is
driven against monkeypatched source gateways. Verifies the faithful port of
``TWSEMCPServer/tools/otc/valuation_holdings.py``.
"""

import asyncio
from decimal import Decimal

from fastmcp import FastMCP

from bawan.market_data.otc import valuation_holdings
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.tpex.pe_qry_date import OtcValuation, OtcValuationReport
from bawan.sources.tpex.qfii import OtcForeignHolding, OtcForeignHoldingDay

TOOL_NAMES = {"get_otc_valuation", "get_otc_foreign_holdings"}


class _StubClient:
    pass


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse", "tpex"}), registered=registered)
    valuation_holdings.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def _valuation(**kw):
    base = {"code": "1240", "name": "茂生農經", "pe": Decimal("11.78"),
            "dividend_per_share": Decimal("3.40000000"), "dividend_year": "113",
            "dividend_yield": Decimal("5.15"), "pb": Decimal("1.17"), "fiscal": "113Q3"}
    base.update(kw)
    return OtcValuation(**base)


def _holding(**kw):
    base = {"rank": 1, "code": "8455", "name": "大拓-KY", "issued_shares": 25219056,
            "available_shares": 3059750, "held_shares": 22159306,
            "available_pct": Decimal("12.13"), "held_pct": Decimal("87.86"),
            "limit_pct": Decimal("100"), "note": ""}
    base.update(kw)
    return OtcForeignHolding(**base)


def test_registers_exactly_two_tools():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"twse", "tpex"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- get_otc_valuation ---


def test_valuation_calls_source_with_date(monkeypatch):
    seen = {}

    def fake(client, date=""):
        seen["date"] = date
        return OtcValuationReport(date="", valuations=[])

    monkeypatch.setattr(valuation_holdings, "otc_valuation_ratios", fake)
    mcp, _ = _register(_StubClient())
    _fn(mcp, "get_otc_valuation")(date="20260929")
    assert seen == {"date": "20260929"}


def test_valuation_empty_names_the_placeholder(monkeypatch):
    monkeypatch.setattr(valuation_holdings, "otc_valuation_ratios",
                        lambda client, date="": OtcValuationReport(date="", valuations=[]))
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_valuation")() == "查無 最新交易日 的上櫃估值資料，請確認該日期為交易日（非假日或週末）"


def test_valuation_empty_with_date_names_it(monkeypatch):
    monkeypatch.setattr(valuation_holdings, "otc_valuation_ratios",
                        lambda client, date="": OtcValuationReport(date="", valuations=[]))
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_valuation")(date="20261301") == "查無 20261301 的上櫃估值資料，請確認該日期為交易日（非假日或週末）"


def test_valuation_renders_one_line_per_stock(monkeypatch):
    report = OtcValuationReport(date="20260929", valuations=[_valuation()])
    monkeypatch.setattr(valuation_holdings, "otc_valuation_ratios", lambda client, date="": report)
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_valuation")() == (
        "共有 1 筆 20260929 上櫃股票本益比、殖利率及股價淨值比：\n"
        "\n"
        "1240 茂生農經 | 本益比: 11.78 | 殖利率: 5.15%（每股股利 3.40000000，股利年度 113）| 股價淨值比: 1.17（財報 113Q3）\n"
    )


def test_valuation_missing_numbers_show_na(monkeypatch):
    report = OtcValuationReport(date="20260929", valuations=[_valuation(pe=None, pb=None, fiscal="")])
    monkeypatch.setattr(valuation_holdings, "otc_valuation_ratios", lambda client, date="": report)
    mcp, _ = _register(_StubClient())
    out = _fn(mcp, "get_otc_valuation")()
    assert "1240 茂生農經 | 本益比: N/A | 殖利率: 5.15%（每股股利 3.40000000，股利年度 113）| 股價淨值比: N/A\n" in out


# --- get_otc_foreign_holdings ---


def test_holdings_calls_source_with_date(monkeypatch):
    seen = {}

    def fake(client, date=""):
        seen["date"] = date
        return OtcForeignHoldingDay(date="", holdings=[])

    monkeypatch.setattr(valuation_holdings, "otc_foreign_holdings", fake)
    mcp, _ = _register(_StubClient())
    _fn(mcp, "get_otc_foreign_holdings")(date="20260929")
    assert seen == {"date": "20260929"}


def test_holdings_empty_names_the_placeholder(monkeypatch):
    monkeypatch.setattr(valuation_holdings, "otc_foreign_holdings",
                        lambda client, date="": OtcForeignHoldingDay(date="", holdings=[]))
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_foreign_holdings")() == "查無 最新交易日 的上櫃外資持股資料，請確認該日期為交易日（非假日或週末）"


def test_holdings_renders_one_line_per_stock(monkeypatch):
    report = OtcForeignHoldingDay(date="20260929", holdings=[_holding()])
    monkeypatch.setattr(valuation_holdings, "otc_foreign_holdings", lambda client, date="": report)
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_foreign_holdings")() == (
        "共有 1 筆 20260929 上櫃股票僑外資及陸資持股（依持股比率排行）：\n"
        "\n"
        "#1 8455 大拓-KY | 外資持股比率:87.86% | 尚可投資比率:12.13% | 投資上限:100% | 持有股數:22,159,306 | 發行股數:25,219,056\n"
    )


def test_holdings_note_appended_when_present(monkeypatch):
    report = OtcForeignHoldingDay(date="20260929", holdings=[_holding(note="已達上限")])
    monkeypatch.setattr(valuation_holdings, "otc_foreign_holdings", lambda client, date="": report)
    mcp, _ = _register(_StubClient())
    out = _fn(mcp, "get_otc_foreign_holdings")()
    assert out.endswith("發行股數:25,219,056 | 備註:已達上限\n")
