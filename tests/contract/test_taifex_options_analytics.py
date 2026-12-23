"""Contract tests for the TAIFEX options analytics tools (bawan.derivatives.taifex.options_analytics).

Pins the reference behaviour of TWSEMCPServer/tools/taifex/options_analytics.py: the openapi
URLs, exact rendered strings (including the right-aligned strike column), and 查無 messages.
"""

import asyncio

from fastmcp import FastMCP

from bawan.derivatives.taifex import options_analytics
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.taifex.helpers import TAIFEX_HEADERS

TOOL_NAMES = {"get_options_delta", "get_options_oi_change"}


class _StubClient:
    """Records fetch_json calls; replies from a queue of canned bodies."""

    def __init__(self, *bodies):
        self._bodies = list(bodies)
        self.calls = []

    def fetch_json(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return self._bodies.pop(0)


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"taifex"}), registered=registered)
    options_analytics.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def _delta_row(contract="TXO", month="202601", call_put="買權", strike="22900", delta="0.5123",
               settle="2026-01-14"):
    return {"Contract": contract, "ContractMonth(Week)": month, "CallPut": call_put,
            "StrikePrice": strike, "Delta": delta, "ContractSettlementDay": settle}


def test_registers_both_tools_with_the_taifex_tag():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"taifex"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- delta ---


def test_delta_requests_the_openapi_url_with_taifex_headers():
    client = _StubClient([])
    mcp, _ = _register(client)
    _fn(mcp, "get_options_delta")()
    assert len(client.calls) == 1
    url, kwargs = client.calls[0]
    assert url == options_analytics._DELTA_URL
    assert kwargs == {"headers": TAIFEX_HEADERS}


def test_delta_empty_and_non_list_replies_share_one_message():
    for body in ([], {"unexpected": "shape"}):
        mcp, _ = _register(_StubClient(body))
        assert _fn(mcp, "get_options_delta")() == "查無選擇權 Delta 資料"


def test_delta_empty_contract_lists_available_codes():
    rows = [_delta_row(contract="TXO"), _delta_row(contract="TEO")]
    mcp, _ = _register(_StubClient(rows))
    assert _fn(mcp, "get_options_delta")(contract="") == (
        "可用選擇權契約代碼（共 2 種）：\nTEO、TXO"
    )


def test_delta_unknown_contract_is_upper_cased_and_lists_codes():
    rows = [_delta_row(contract="TXO"), _delta_row(contract="TEO")]
    mcp, _ = _register(_StubClient(rows))
    assert _fn(mcp, "get_options_delta")(contract="zzz") == "查無契約 ZZZ。可用代碼：TEO, TXO"


def test_delta_without_month_lists_available_months():
    rows = [_delta_row(month="202601"), _delta_row(month="202602")]
    mcp, _ = _register(_StubClient(rows))
    assert _fn(mcp, "get_options_delta")(contract="TXO") == (
        "契約 TXO 可用到期月份（共 2 個）：\n202601、202602\n請指定 contract_month 參數以查詢 Delta 值。"
    )


def test_delta_unknown_month_has_its_own_message():
    mcp, _ = _register(_StubClient([_delta_row(month="202601")]))
    assert _fn(mcp, "get_options_delta")(contract="TXO", contract_month="209912") == (
        "查無 TXO 在月份 209912 的 Delta 資料"
    )


def test_delta_renders_strikes_right_aligned_and_filters_call_put():
    rows = [_delta_row(call_put="買權", strike="22900", delta="0.5123"),
            _delta_row(call_put="賣權", strike="22800", delta="-0.4877")]
    header = "【選擇權 Delta 值】TXO | 到期月份:202601 | 結算日:2026-01-14\n"
    mcp, _ = _register(_StubClient(rows, rows))
    assert _fn(mcp, "get_options_delta")(contract="txo", contract_month="202601", call_put="買權") == (
        header + "\n  買權 履約價:   22900  Delta:0.5123"
    )
    assert _fn(mcp, "get_options_delta")(contract="TXO", contract_month="202601") == (
        header + "\n  買權 履約價:   22900  Delta:0.5123\n  賣權 履約價:   22800  Delta:-0.4877"
    )


# --- open interest change ---


def test_oi_change_requests_the_openapi_url_with_taifex_headers():
    client = _StubClient([])
    mcp, _ = _register(client)
    _fn(mcp, "get_options_oi_change")()
    assert len(client.calls) == 1
    url, kwargs = client.calls[0]
    assert url == options_analytics._OI_CHANGE_URL
    assert kwargs == {"headers": TAIFEX_HEADERS}


def test_oi_change_empty_reply_has_its_own_message():
    mcp, _ = _register(_StubClient([]))
    assert _fn(mcp, "get_options_oi_change")() == "查無台指選擇權未平倉量增減資料"


def _oi_row(change):
    return {"Date": "2026-12-12", "OpenInterest": "123456", "PreviousDay": "2026-12-11",
            "PreviousDayOpenInterest": "123000", "Change": change}


def _oi_expected(direction):
    return (
        "【台指選擇權每日未平倉量增減】\n"
        "\n"
        "今日（2026-12-12）未平倉量：123456\n"
        "前一交易日（2026-12-11）未平倉量：123000\n"
        f"增減：{direction} "
    )


def test_oi_change_marks_up_down_and_flat():
    mcp, _ = _register(_StubClient([_oi_row("456")], [_oi_row("-456")], [_oi_row("0")]))
    assert _fn(mcp, "get_options_oi_change")() == _oi_expected("▲") + "456"
    assert _fn(mcp, "get_options_oi_change")() == _oi_expected("▼") + "-456"
    assert _fn(mcp, "get_options_oi_change")() == _oi_expected("─") + "0"


def test_oi_change_non_numeric_change_renders_without_direction():
    mcp, _ = _register(_StubClient([_oi_row("abc")]))
    assert _fn(mcp, "get_options_oi_change")() == _oi_expected("") + "abc"
