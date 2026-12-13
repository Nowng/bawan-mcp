"""Contract tests for the OTC (TPEx) whole-market daily close tool (D5, node
``bawan.marketdata.otc-daily-close``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP``. The latest-day path is driven against a recording client
(openapi rows); the past-date path against a monkeypatched ``otc_daily_quotes`` gateway. Verifies
the faithful port of ``TWSEMCPServer/tools/otc/daily_close.py``.
"""

import asyncio
from decimal import Decimal

import pytest
from fastmcp import FastMCP

from bawan.market_data.otc import daily_close
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.tpex.daily_quotes import ALL_SECURITIES, STOCKS_AND_ETFS, OtcQuote, OtcQuoteDay


TOOL_NAMES = {"get_otc_daily"}
TPEX_DAILY_CLOSE_URL = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_daily_close_quotes"


class _StubClient:
    pass


class _FakeClient:
    def __init__(self, body):
        self._body = body
        self.calls = []

    def fetch_json(self, url, params=None, **kwargs):
        self.calls.append((url, params))
        return self._body


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse", "tpex"}), registered=registered)
    daily_close.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def _row(code, name, **kw):
    base = {"Date": "20260929", "Close": "45.6", "Change": "+0.50", "Open": "45.0", "High": "46.0",
            "Low": "44.5", "Average": "45.2", "TradingShares": "1,234", "TransactionAmount": "55,678",
            "TransactionNumber": "123"}
    base.update(kw)
    return {"SecuritiesCompanyCode": code, "CompanyName": name, **base}


def _quote(code, name, **kw):
    base = {"close": Decimal("45.6"), "change": "+0.50", "open": Decimal("45.0"), "high": Decimal("46.0"),
            "low": Decimal("44.5"), "volume": 1234, "value": 55678, "transactions": 123,
            "last_bid": Decimal("45.5"), "last_ask": Decimal("45.7")}
    base.update(kw)
    return OtcQuote(code=code, name=name, **base)


# --- registration ---


def test_registers_exactly_one_tool():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"twse", "tpex"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- latest-day path (inline openapi fetch) ---


def test_latest_fetches_the_tpex_openapi_close_url():
    client = _FakeClient([])
    mcp, _ = _register(client)
    _fn(mcp, "get_otc_daily")()
    assert client.calls == [(TPEX_DAILY_CLOSE_URL, None)]


def test_latest_empty_reply_has_its_own_message():
    mcp, _ = _register(_FakeClient([]))
    assert _fn(mcp, "get_otc_daily")() == "查無上櫃市場收盤行情資料"


def test_latest_renders_header_and_one_line_per_security():
    mcp, _ = _register(_FakeClient([_row("6113", "亞光")]))
    assert _fn(mcp, "get_otc_daily")() == (
        "【上櫃市場收盤行情 20260929】（共 1 筆）\n"
        "\n"
        "6113 亞光 | 收: 45.6 | 漲跌: +0.50 | 開: 45.0 | 高: 46.0 | 低: 44.5 | 均價: 45.2 | 量: 1,234 | 金額: 55,678 | 筆數: 123"
    )


def test_latest_missing_fields_fall_back_to_placeholders():
    mcp, _ = _register(_FakeClient([{"SecuritiesCompanyCode": "6113", "CompanyName": "亞光", "Date": "20260929"}]))
    out = _fn(mcp, "get_otc_daily")()
    assert "6113 亞光 | 收: - | 漲跌: - | 開: - | 高: - | 低: - | 均價: - | 量: - | 金額: - | 筆數: -" in out


def test_latest_stock_no_not_present_names_the_code():
    mcp, _ = _register(_FakeClient([_row("6113", "亞光")]))
    assert _fn(mcp, "get_otc_daily")(stock_no="9999") == "查無上櫃股票代號 9999 的收盤行情"


def test_latest_name_not_present_names_the_keyword():
    mcp, _ = _register(_FakeClient([_row("6113", "亞光")]))
    assert _fn(mcp, "get_otc_daily")(name="ZZZ") == "查無名稱包含「ZZZ」的上櫃股票收盤行情"


def test_latest_partial_page_shows_span_and_more_footer():
    body = [_row(f"61{10 + i}", f"股票{i}") for i in range(3)]
    mcp, _ = _register(_FakeClient(body))
    out = _fn(mcp, "get_otc_daily")(limit=2, offset=0)
    assert out.startswith("【上櫃市場收盤行情 20260929】（共 3 筆，顯示第 1–2 筆）\n")
    assert "... 還有 1 筆，使用 offset=2 查看更多" in out


def test_latest_offset_past_the_last_row_is_out_of_range():
    body = [_row("6113", "亞光") for _ in range(3)]
    mcp, _ = _register(_FakeClient(body))
    assert _fn(mcp, "get_otc_daily")(limit=2, offset=10) == "offset=10 已超出範圍，上櫃市場收盤行情資料共 3 筆。"


# --- past-date path (website source gateway) ---


def test_past_date_no_data_names_the_date(monkeypatch):
    monkeypatch.setattr(daily_close, "otc_daily_quotes", lambda client, date, security_type=STOCKS_AND_ETFS: None)
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_daily")(date="20261301") == (
        "查無 20261301 的上櫃收盤行情，請確認該日期為交易日（非假日或週末）"
    )


def test_past_date_renders_via_format_list_response(monkeypatch):
    day = OtcQuoteDay(date="20260929", group="股票及ETF", quotes=[_quote("6113", "亞光")])
    monkeypatch.setattr(daily_close, "otc_daily_quotes", lambda client, date, security_type=STOCKS_AND_ETFS: day)
    mcp, _ = _register(_StubClient())
    assert _fn(mcp, "get_otc_daily")(date="20260929") == (
        "共有 1 筆 20260929 上櫃股票及 ETF收盤行情（成交量值不含定價交易）：\n"
        "\n"
        "6113 亞光 | 收: 45.6 | 漲跌: +0.50 | 開: 45.0 | 高: 46.0 | 低: 44.5 | 量: 1,234 | 金額: 55,678 | 筆數: 123 | 最後買/賣: 45.5/45.7\n"
    )


def test_past_date_warrant_code_refetches_all_securities(monkeypatch):
    calls = []
    stocks = OtcQuoteDay(date="20260929", group="股票及ETF", quotes=[_quote("6113", "亞光")])
    warrant = _quote("00679B", "元大美債20B", close=None, change="---", open=None, high=None, low=None,
                     volume=None, value=None, transactions=None, last_bid=None, last_ask=None)
    allsec = OtcQuoteDay(date="20260929", group="全部", quotes=[_quote("6113", "亞光"), warrant])

    def fake(client, date, security_type=STOCKS_AND_ETFS):
        calls.append(security_type)
        return stocks if security_type == STOCKS_AND_ETFS else allsec

    monkeypatch.setattr(daily_close, "otc_daily_quotes", fake)
    mcp, _ = _register(_StubClient())
    out = _fn(mcp, "get_otc_daily")(date="20260929", stock_no="00679B")
    assert calls == [STOCKS_AND_ETFS, ALL_SECURITIES]
    assert out == (
        "共有 1 筆 20260929 上櫃含權證等全部證券收盤行情（成交量值不含定價交易）：\n"
        "\n"
        "00679B 元大美債20B | 收: ---- | 漲跌: --- | 開: ---- | 高: ---- | 低: ---- | 量: -- | 金額: -- | 筆數: -- | 最後買/賣: ----/----\n"
    )
