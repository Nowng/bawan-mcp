"""Contract tests for the OTC (TPEx) individual-stock monthly trading history tool (D5,
node ``bawan.marketdata.otc-history``).

Offline: registration is inspected through a real ``ToolRegistrar`` over ``FastMCP``; rendering is
driven against a monkeypatched source gateway. Verifies the faithful port of
``TWSEMCPServer/tools/otc/history.py``. ``get_otc_stock_history`` and ``get_otc_margin_balance``
are ported; the institutional-investor sub-tool is DEFERRED per the porting contract
(``utils.institutional`` → P2c; Ruling D5-otc-margin, 2026-12-13).
"""

import asyncio
from datetime import date
from decimal import Decimal

from fastmcp import FastMCP

from bawan.market_data.otc import history
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.tpex.margin_balance import (
    OtcCreditSide,
    OtcMarginBalance,
    OtcMarginDay,
    OtcMarginTotal,
)
from bawan.sources.tpex.trading_stock import TradingStockMonth, TradingStockRow

# P3e: get_otc_institutional added (TWSEMCPServer/tools/otc/history.py:57-108, node
# bawan.marketdata.otc-history).
TOOL_NAMES = {"get_otc_stock_history", "get_otc_margin_balance", "get_otc_institutional"}


class _StubClient:
    pass


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse", "tpex"}), registered=registered)
    history.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def _row(**kw):
    base = {"day": date(2026, 10, 1), "lots": 24330, "value_thousands": 26580157,
            "open": Decimal("1055.00"), "high": Decimal("1135.00"), "low": Decimal("1045.00"),
            "close": Decimal("1085.00"), "change": "50.00", "transactions": 39220}
    base.update(kw)
    return TradingStockRow(**base)


def test_registers_exactly_three_tools():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"twse", "tpex"}) for tags in registered.tags.values())
    assert registered.structured == set()


def test_calls_source_with_year_and_month(monkeypatch):
    seen = {}

    def fake(client, code, year, month):
        seen.update(code=code, year=year, month=month)
        return None

    monkeypatch.setattr(history, "trading_stock_month", fake)
    mcp, _ = _register(_StubClient())
    _fn(mcp, "get_otc_stock_history")(code="6488", date="20261015")
    assert seen == {"code": "6488", "year": 2026, "month": 10}


def test_no_data_names_the_code_and_month(monkeypatch):
    monkeypatch.setattr(history, "trading_stock_month", lambda client, code, year, month: None)
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_stock_history")(code="6488", date="20261015") == (
        "查無上櫃股票 6488 在 202610 的成交資料（請確認為上櫃股票代號，上市股票請用 get_stock_history）"
    )


def test_renders_month_header_and_one_line_per_day(monkeypatch):
    month_obj = TradingStockMonth(code="6488", name="測試", rows=[_row()])
    monkeypatch.setattr(history, "trading_stock_month", lambda client, code, year, month: month_obj)
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_stock_history")(code="6488", date="20261015") == (
        "【6488 測試 上櫃個股日成交資訊 2026-10】（共 1 個交易日）\n"
        "115/10/01 | 開:1,055.00 高:1,135.00 低:1,045.00 收:1,085.00 漲跌:50.00 | 量:24,330張 值:26,580,157仟元 筆數:39,220"
    )


def test_multiple_days_no_blank_line_after_header(monkeypatch):
    month_obj = TradingStockMonth(code="6488", name="測試", rows=[
        _row(),
        _row(day=date(2026, 10, 2), open=Decimal("1085.00"), high=Decimal("1090.00"),
             low=Decimal("1080.00"), close=Decimal("1084.50"), change="-0.50",
             lots=20000, value_thousands=21700000, transactions=35000),
    ])
    monkeypatch.setattr(history, "trading_stock_month", lambda client, code, year, month: month_obj)
    mcp, _ = _register(_StubClient())
    out = _fn(mcp, "get_otc_stock_history")(code="6488", date="20261015")
    lines = out.split("\n")
    assert lines[0] == "【6488 測試 上櫃個股日成交資訊 2026-10】（共 2 個交易日）"
    assert lines[1] == "115/10/01 | 開:1,055.00 高:1,135.00 低:1,045.00 收:1,085.00 漲跌:50.00 | 量:24,330張 值:26,580,157仟元 筆數:39,220"
    assert lines[2] == "115/10/02 | 開:1,085.00 高:1,090.00 低:1,080.00 收:1,084.50 漲跌:-0.50 | 量:20,000張 值:21,700,000仟元 筆數:35,000"
    assert len(lines) == 3


def _side(**kw):
    base = {"previous": 100, "buy": 10, "sell": 5, "repaid": 3, "balance": 102, "finance": 1,
            "usage": Decimal("1.04"), "limit": 2658048}
    base.update(kw)
    return OtcCreditSide(**base)


def _balance_row(**kw):
    base = {"code": "6488", "name": "測試", "margin": _side(),
            "short": _side(previous=50, buy=2, sell=1, repaid=1, balance=50, finance=0,
                           usage=Decimal("0.5"), limit=2658048),
            "offset": 2, "note": "OX"}
    base.update(kw)
    return OtcMarginBalance(**base)


def _totals():
    return [OtcMarginTotal(label="合計(張)", margin_balance=2474629, short_balance=94884),
            OtcMarginTotal(label="融資金(仟元)", margin_balance=117038761, short_balance=None)]


_MARGIN_HEADER = "共有 {n} 筆 20261015 上櫃融資融券餘額（單位：張）：\n\n"
_ROW_A = ("6488 測試 | 融資: 前日100 買10 賣5 現償3 餘額102 使用率1.04% 限額2,658,048 | "
          "融券: 前日50 賣1 買2 券償1 餘額50 使用率0.5% | 資券相抵2 | 備註:OX\n")
_ROW_B = ("6231 系統 | 融資: 前日10 買1 賣2 現償0 餘額9 使用率0.1% 限額1,000,000 | "
          "融券: 前日5 賣1 買0 券償0 餘額4 使用率0.0% | 資券相抵--\n")
_TOTALS_SUFFIX = ("\n\n全市場合計: 合計(張) 資餘額2,474,629 券餘額94,884 / "
                  "融資金(仟元) 資餘額117,038,761")


def _patch_margin(monkeypatch, day):
    monkeypatch.setattr(history, "otc_margin_balances", lambda client, date="": day)


def test_margin_balance_no_data(monkeypatch):
    _patch_margin(monkeypatch, OtcMarginDay(date="", balances=[], totals=[]))
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_margin_balance")(date="20261015") == (
        "查無 20261015 的上櫃融資融券資料，請確認該日期為交易日（非假日或週末）"
    )


def test_margin_balance_renders_rows_and_totals(monkeypatch):
    row_b = _balance_row(code="6231", name="系統",
                         margin=_side(previous=10, buy=1, sell=2, repaid=0, balance=9, finance=0,
                                      usage=Decimal("0.1"), limit=1000000),
                         short=_side(previous=5, buy=0, sell=1, repaid=0, balance=4, finance=0,
                                     usage=Decimal("0.0"), limit=1000000),
                         offset=None, note="")
    _patch_margin(monkeypatch, OtcMarginDay(date="20261015", balances=[_balance_row(), row_b],
                                            totals=_totals()))
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_margin_balance")(date="20261015") == (
        _MARGIN_HEADER.format(n=2) + _ROW_A + _ROW_B + _TOTALS_SUFFIX
    )


def test_margin_balance_stock_filter_skips_totals(monkeypatch):
    row_b = _balance_row(code="6231", name="系統")
    _patch_margin(monkeypatch, OtcMarginDay(date="20261015", balances=[_balance_row(), row_b],
                                            totals=_totals()))
    mcp, _ = _register(_StubClient())
    out = _fn(mcp, "get_otc_margin_balance")(date="20261015", stock_no="6488")
    assert out == _MARGIN_HEADER.format(n=1) + _ROW_A
    assert "全市場合計" not in out
