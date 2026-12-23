"""Contract tests for the macro CBC exchange-rate tool group (D8, node ``bawan.marketdata.macro-exchange-rates``).

Offline: no MCP server process, no live API. Registration is inspected through a real ``ToolRegistrar``
over ``FastMCP`` (``RegisteredTools`` collects the tool names); the render path runs against a scripted
local server (``tests.helpers.scripted_server``) with the B5 CBC source URL monkeypatched to it.
Verifies the faithful port of ``TWSEMCPServer/tools/macro/exchange_rates.py``.
"""

import asyncio
import json
from datetime import date, timedelta

from fastmcp import FastMCP

from bawan.market_data.macro import exchange_rates as macro_xr
from bawan.market_data.macro import register_tools as register_group_tools
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.cbc import exchange_rates as cbc_source
from tests.helpers import scripted_server

# --- canned BP01D01 payload (reference shape: meta.last_updated + data.structure.Table1 + dataSets) ---

CBC_CURRENCIES = ["新台幣NTD/USD", "日圓JPY/USD", "歐元USD/EUR"]
CBC_ROWS = [
    ["20260925", "31.852", "0.2150", "1.6560"],
    ["20260926", "31.900", "0.2155", "1.6600"],
    ["20260929", "32.100", "0.2160", "-"],  # 歐元 not published that day -> "-" -> None
    ["20260930", "31.850", "0.2145", "1.6550"],
]


def _cbc_payload(rows=None):
    return {
        "meta": {"title": "我國與主要貿易對手通貨對美元之匯率依期間", "last_updated": "2026-10-01"},
        "data": {
            "structure": {"Table1": [{"data": c} for c in CBC_CURRENCIES]},
            "dataSets": CBC_ROWS if rows is None else rows,
        },
    }


class _StubClient:
    """Registration never issues HTTP; a stub keeps the registration tests offline."""

    def fetch_json(self, *args, **kwargs):
        raise AssertionError("no HTTP expected during registration")


def _call_get_exchange_rates(monkeypatch, args, payload):
    """Register the ported tool over a scripted CBC server and invoke it; return the tool's text."""
    body = json.dumps(payload).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        monkeypatch.setattr(cbc_source, "URL", f"{base}/API/DataAPI/Get")
        client = TWSEAPIClient(base_url=base, user_agent="test")
        mcp = FastMCP("t")
        macro_xr.register_tools(ToolRegistrar(mcp, tags=frozenset({"cbc"})), client=client)
        result = asyncio.run(mcp.call_tool("get_exchange_rates", args))
        return result.content[0].text


# --- registration (EARS: one tool, text-only, tagged) ---


def test_module_registers_get_exchange_rates():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"cbc"}), registered=registered)
    macro_xr.register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == {"get_exchange_rates"}  # names + count
    assert registered.tags["get_exchange_rates"] == frozenset({"cbc"})  # tags applied
    assert registered.structured == set()  # str tool -> output_schema=None (text-only)


def test_group_register_tools_delegates_to_both_macro_modules():
    # bawan/market_data/macro/__init__.py exposes register_tools delegating to exchange_rates + ndc_indicators.
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"cbc", "ndc"}), registered=registered)
    register_group_tools(registrar, client=_StubClient())
    assert set(registered.tags) == {
        "get_exchange_rates",
        "get_business_cycle_indicators",
        "get_taiwan_pmi",
    }


# --- render path (EARS: default last days, currency filter, not-found messages, 120-day cap) ---


def test_default_returns_latest_days_all_currencies(monkeypatch):
    # No args -> last DEFAULT_DAYS (10) trading days, every currency; the "-" day skips the missing column.
    text = _call_get_exchange_rates(monkeypatch, {}, _cbc_payload())
    assert text == (
        "【中央銀行 主要貿易對手通貨對美元匯率】（資料更新至 2026-10-01）\n"
        "2026-09-25 | 新台幣NTD/USD:31.852 | 日圓JPY/USD:0.2150 | 歐元USD/EUR:1.6560\n"
        "2026-09-26 | 新台幣NTD/USD:31.900 | 日圓JPY/USD:0.2155 | 歐元USD/EUR:1.6600\n"
        "2026-09-29 | 新台幣NTD/USD:32.100 | 日圓JPY/USD:0.2160\n"
        "2026-09-30 | 新台幣NTD/USD:31.850 | 日圓JPY/USD:0.2145 | 歐元USD/EUR:1.6550"
    )


def test_currency_filter_selects_matching_columns(monkeypatch):
    text = _call_get_exchange_rates(monkeypatch, {"currency": "JPY"}, _cbc_payload())
    assert "日圓JPY/USD:0.2150" in text
    assert "新台幣NTD/USD" not in text
    assert "歐元USD/EUR" not in text


def test_unknown_currency_lists_available(monkeypatch):
    text = _call_get_exchange_rates(monkeypatch, {"currency": "XXX"}, _cbc_payload())
    assert text == "查無幣別「XXX」，可用幣別: 新台幣NTD/USD, 日圓JPY/USD, 歐元USD/EUR"


def test_date_range_filters_days(monkeypatch):
    text = _call_get_exchange_rates(
        monkeypatch, {"start_date": "20260926", "end_date": "20260929"}, _cbc_payload()
    )
    assert "2026-09-26 |" in text
    assert "2026-09-29 |" in text
    assert "2026-09-25" not in text
    assert "2026-09-30" not in text


def test_empty_range_returns_not_found_message(monkeypatch):
    text = _call_get_exchange_rates(monkeypatch, {"start_date": "20300101"}, _cbc_payload())
    assert text == "查無 20300101～最新 的匯率資料（資料最新至 20260930）"


def test_range_over_max_days_capped_with_note(monkeypatch):
    # 130 days from 2026-05-04; start_date before all of them -> range = 130 -> capped to last MAX_DAYS=120.
    first = date(2026, 5, 4)
    rows = [
        [(first + timedelta(days=i)).strftime("%Y%m%d"), "31.0", "0.21", "1.65"] for i in range(130)
    ]
    text = _call_get_exchange_rates(monkeypatch, {"start_date": "20260101"}, _cbc_payload(rows))
    assert "僅顯示最後 120 個交易日" in text
    lines = text.split("\n")
    assert len(lines) == 121  # header + 120 capped days
    assert lines[1].startswith("2026-05-14 |")  # 130 - 120 = 10 days dropped from the front
    assert "2026-05-04" not in text


def test_no_data_returns_message(monkeypatch):
    text = _call_get_exchange_rates(monkeypatch, {}, _cbc_payload(rows=[]))
    assert text == "目前沒有央行匯率資料。"
