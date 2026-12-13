"""Contract tests for the OTC institutional-summary tool (node ``bawan.chips.otc-institutional-summary``).

Pins the reference behaviour of TWSEMCPServer/tools/otc/institutional_summary.py: the
``TPEX_PERIODS`` / ``SCOPES`` mapping (prod 1 上櫃股票 / 0 上櫃有價證券), the request shape
(no pagination — 8 rows max), the ``yi()`` 億元 rendering with the raw 元 in parentheses, the
subtitle-or-generated heading, and the 查無 message per period. Offline: a stub client records
``fetch_json`` calls and replays the canned TPEx fixture (``tests/fixtures/tpex/insti_summary.json``)
through the real source gateway, the seam the ported tool calls it through.
"""

import asyncio
import json
import typing
from pathlib import Path
from typing import Any, Dict, List

from fastmcp import FastMCP

from bawan.chips import otc_institutional_summary
from bawan.platform.registry import RegisteredTools, ToolRegistrar

TOOL_NAME = "get_otc_institutional_summary"
_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "tpex"

OTC_OUT = (
    "【114年01月03日上櫃股票三大法人日彙總交易資訊】（單位：億元）\n"
    "\n"
    "外資及陸資合計：買進 203.10 億 | 賣出 178.80 億 | 買賣超 24.30 億（2,429,676,500 元）\n"
    "外資及陸資(不含自營商)：買進 198.80 億 | 賣出 175.00 億 | 買賣超 23.80 億（2,380,000,000 元）\n"
    "外資自營商：買進 4.30 億 | 賣出 3.80 億 | 買賣超 0.50 億（49,676,500 元）\n"
    "投信：買進 12.00 億 | 賣出 11.00 億 | 買賣超 1.00 億（100,000,000 元）\n"
    "自營商合計：買進 35.00 億 | 賣出 34.00 億 | 買賣超 1.00 億（100,000,000 元）\n"
    "自營商(自行買賣)：買進 30.00 億 | 賣出 29.00 億 | 買賣超 1.00 億（100,000,000 元）\n"
    "自營商(避險)：買進 5.00 億 | 賣出 5.00 億 | 買賣超 0.00 億（0 元）\n"
    "三大法人合計*：買進 250.10 億 | 賣出 223.80 億 | 買賣超 26.30 億（2,629,676,500 元）"
)
EMPTY_DAY = "查無 最新交易日 的上櫃三大法人買賣金額（日），請確認該日期為交易日（非假日或週末）"
EMPTY_WEEK = "查無 最新交易日 的上櫃三大法人買賣金額（週），請確認該日期為交易日（非假日或週末）"
EMPTY_MONTH = "查無 最新交易日 的上櫃三大法人買賣金額（月），請確認該日期為交易日（非假日或週末）"
EMPTY_DATED = "查無 20250104 的上櫃三大法人買賣金額（日），請確認該日期為交易日（非假日或週末）"
HEADING_STOCKS = "【20250103 上櫃股票三大法人買賣金額】（單位：億元）"
HEADING_ALL = "【20250103 上櫃有價證券（含 ETF 等）三大法人買賣金額】（單位：億元）"


class _StubClient:
    """Records fetch_json calls and replays one canned TPEx body."""

    def __init__(self, reply: Dict[str, Any]):
        self._reply = reply
        self.calls: List[Dict[str, Any]] = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.calls.append({"url": url, "params": params, "cache_ttl": cache_ttl})
        return self._reply


def _fixture() -> Dict[str, Any]:
    return json.loads((_FIXTURES / "insti_summary.json").read_bytes().decode("utf-8"))


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"tpex"}), registered=registered)
    otc_institutional_summary.register_tools(registrar, client=client)
    return mcp, registered


def _tool(mcp, name):
    return asyncio.run(mcp.get_tool(name))


def _fn(mcp, name):
    return _tool(mcp, name).fn


# --- registration & schema ---


def test_registers_the_tool_with_the_tpex_tag():
    _, registered = _register(_StubClient(_fixture()))
    assert set(registered.tags) == {TOOL_NAME}
    assert registered.tags[TOOL_NAME] == frozenset({"tpex"})
    assert registered.structured == set()


def test_tool_schema_has_no_pagination_and_the_three_params():
    mcp, _ = _register(_StubClient(_fixture()))
    params = _tool(mcp, TOOL_NAME).parameters
    props = params["properties"]
    assert set(props) == {"date", "period", "scope"}  # no limit/offset: 8 rows max, no pagination
    assert props["date"]["default"] == ""
    assert props["date"]["pattern"] == r"^(\d{8})?$"
    assert props["period"]["default"] == "day"
    assert props["period"]["enum"] == ["day", "week", "month"]
    assert props["scope"]["default"] == "stocks"
    assert props["scope"]["enum"] == ["stocks", "all"]


# --- module constants ---


def test_tpex_periods_maps_to_the_website_type():
    assert otc_institutional_summary.TPEX_PERIODS == {"day": "Daily", "week": "Weekly", "month": "Monthly"}


def test_scopes_maps_to_prod_and_label():
    assert otc_institutional_summary.SCOPES == {
        "stocks": ("1", "上櫃股票"),
        "all": ("0", "上櫃有價證券（含 ETF 等）"),
    }


def test_scope_literal_covers_the_scopes_keys():
    assert typing.get_args(otc_institutional_summary.Scope) == ("stocks", "all")


# --- rendering ---


def test_default_renders_byte_exact():
    mcp, _ = _register(_StubClient(_fixture()))
    assert _fn(mcp, TOOL_NAME)() == OTC_OUT


def test_default_request_shape():
    client = _StubClient(_fixture())
    mcp, _ = _register(client)
    _fn(mcp, TOOL_NAME)()
    call = client.calls[0]
    assert call["url"] == "https://www.tpex.org.tw/www/zh-tw/insti/summary"
    assert call["params"] == {"type": "Daily", "prod": "1", "response": "json"}
    assert call["cache_ttl"] == 600


def test_week_scope_all_request_shape():
    client = _StubClient(_fixture())
    mcp, _ = _register(client)
    out = _fn(mcp, TOOL_NAME)(period="week", scope="all")
    assert client.calls[0]["params"] == {"type": "Weekly", "prod": "0", "response": "json"}
    assert out.startswith("【114年01月03日上櫃股票三大法人日彙總交易資訊】（單位：億元）")


def test_month_request_shape():
    client = _StubClient(_fixture())
    mcp, _ = _register(client)
    _fn(mcp, TOOL_NAME)(period="month")
    assert client.calls[0]["params"] == {"type": "Monthly", "prod": "1", "response": "json"}


def test_date_is_sent_slash_formatted():
    # Codepoint-verified: slash_date emits U+002F '/' separators ("2025/01/03"), the form
    # TPEx's website endpoints take — not dashes. Both ref and target gateways agree byte-for-byte.
    client = _StubClient(_fixture())
    mcp, _ = _register(client)
    _fn(mcp, TOOL_NAME)(date="20250103")
    date = client.calls[0]["params"]["date"]
    assert [ord(c) for c in date] == [0x32, 0x30, 0x32, 0x35, 0x2F, 0x30, 0x31, 0x2F, 0x30, 0x33]
    assert date == "2025/01/03"
    assert client.calls[0]["params"] == {"type": "Daily", "prod": "1",
                                         "date": "2025/01/03", "response": "json"}


# --- empty / fallback paths ---


def _empty_reply():
    return {"stat": "ok", "tables": [{"fields": [], "data": []}]}


def test_empty_amounts_has_its_own_message_per_period():
    mcp, _ = _register(_StubClient(_empty_reply()))
    assert _fn(mcp, TOOL_NAME)() == EMPTY_DAY
    assert _fn(mcp, TOOL_NAME)(period="week") == EMPTY_WEEK
    assert _fn(mcp, TOOL_NAME)(period="month") == EMPTY_MONTH


def test_empty_amounts_with_a_date_names_it():
    mcp, _ = _register(_StubClient(_empty_reply()))
    assert _fn(mcp, TOOL_NAME)(date="20250104") == EMPTY_DATED


def _no_subtitle_fixture(date="20250103"):
    reply = _fixture()
    reply["tables"][0]["subtitle"] = ""
    reply["date"] = date
    return reply


def test_missing_subtitle_falls_back_to_a_generated_heading():
    mcp, _ = _register(_StubClient(_no_subtitle_fixture()))
    out = _fn(mcp, TOOL_NAME)()
    assert out.startswith(HEADING_STOCKS)


def test_generated_heading_uses_the_scope_label():
    mcp, _ = _register(_StubClient(_no_subtitle_fixture()))
    out = _fn(mcp, TOOL_NAME)(date="20250103", scope="all")
    assert out.startswith(HEADING_ALL)
