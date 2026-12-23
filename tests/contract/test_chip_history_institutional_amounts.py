"""Contract tests for the market institutional amounts tool (bawan.chips.institutional_amounts).

Pins the reference behaviour of TWSEMCPServer/tools/history/institutional_amounts.py: the
week-mode anchor walk (≤5 days from week_start), month always sending monthDate, the latest-day
fallback for week/month without a date, and the exact 億-rendered output.
"""

import asyncio

from fastmcp import FastMCP

from bawan.chips import institutional_amounts
from bawan.platform.registry import RegisteredTools, ToolRegistrar

TOOL_NAME = "get_market_institutional_amounts_history"


class _StubClient:
    """Records fetch_json calls; replies from a queue of canned bodies. The last body repeats
    once the queue is exhausted, so one FAIL body can serve a whole week walk-back."""

    def __init__(self, *bodies):
        self._bodies = list(bodies)
        self.calls = []

    def fetch_json(self, url, **kwargs):
        self.calls.append((url, kwargs))
        if not self._bodies:
            raise AssertionError("no canned body left for this call")
        if len(self._bodies) > 1:
            return self._bodies.pop(0)
        return self._bodies[0]


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    institutional_amounts.register_tools(registrar, client=client)
    return mcp, registered


def _tool(mcp, name):
    return asyncio.run(mcp.get_tool(name))


def _fn(mcp, name):
    return _tool(mcp, name).fn


_ROWS = [
    ["自營商(自行買賣)", "4,161,637,637", "4,078,689,337", "82,948,300"],
    ["合計", "100,000,000", "150,000,000", "-50,000,000"],
]


def _payload(*rows, stat="OK", date="20250103", title="114年01月03日 三大法人買賣金額統計表"):
    return {
        "stat": stat,
        "date": date,
        "title": title,
        "fields": ["單位名稱", "買進金額", "賣出金額", "買賣差額"],
        "data": list(rows) if rows else [],
    }


_DAY_OUT = (
    "【114年01月03日 三大法人買賣金額統計表】（單位：億元）\n"
    "\n"
    "自營商(自行買賣)：買進 41.62 億 | 賣出 40.79 億 | 買賣差額 0.83 億（82,948,300 元）\n"
    "合計：買進 1.00 億 | 賣出 1.50 億 | 買賣差額 -0.50 億（-50,000,000 元）"
)


def test_registers_the_tool_with_the_twse_tag():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == {TOOL_NAME}
    assert registered.tags[TOOL_NAME] == frozenset({"twse"})
    assert registered.structured == set()


def test_tool_schema_defaults():
    mcp, _ = _register(_StubClient())
    params = _tool(mcp, TOOL_NAME).parameters
    assert params.get("required", []) == []
    props = params["properties"]
    assert set(props) == {"date", "period"}
    assert props["date"]["default"] == ""
    assert props["period"]["default"] == "day"
    assert sorted(props["period"]["enum"]) == ["day", "month", "week"]


def test_day_sends_day_date_and_renders_the_amounts():
    client = _StubClient(_payload(*_ROWS))
    mcp, _ = _register(client)
    assert _fn(mcp, TOOL_NAME)(date="20250103") == _DAY_OUT
    url, kwargs = client.calls[0]
    assert url.endswith("/rwd/zh/fund/BFI82U")
    assert kwargs["params"] == {"response": "json", "type": "day", "dayDate": "20250103"}


def test_day_without_a_date_omits_day_date():
    client = _StubClient(_payload(*_ROWS))
    mcp, _ = _register(client)
    _fn(mcp, TOOL_NAME)()
    assert client.calls[0][1]["params"] == {"response": "json", "type": "day"}


def test_date_is_stripped_before_use():
    client = _StubClient(_payload(*_ROWS))
    mcp, _ = _register(client)
    assert _fn(mcp, TOOL_NAME)(date=" 20250103 ") == _DAY_OUT
    assert client.calls[0][1]["params"]["dayDate"] == "20250103"


def test_title_falls_back_when_the_reply_has_none():
    mcp, _ = _register(_StubClient(_payload(*_ROWS, title="")))
    out = _fn(mcp, TOOL_NAME)(date="20250103")
    assert out.startswith("【三大法人買賣金額統計表】（單位：億元）\n")


def test_month_always_sends_month_date():
    client = _StubClient(_payload(*_ROWS, date="20250131"))
    mcp, _ = _register(client)
    _fn(mcp, TOOL_NAME)(date="20250115", period="month")
    assert len(client.calls) == 1  # no latest-day lookup when a date is given
    assert client.calls[0][1]["params"] == {"response": "json", "type": "month", "monthDate": "20250115"}


def test_month_without_a_date_anchors_on_the_latest_day():
    client = _StubClient(_payload(*_ROWS, date="20250103"), _payload(*_ROWS, date="20250131"))
    mcp, _ = _register(client)
    _fn(mcp, TOOL_NAME)(period="month")
    assert client.calls[0][1]["params"] == {"response": "json", "type": "day"}
    assert client.calls[1][1]["params"] == {"response": "json", "type": "month", "monthDate": "20250103"}


def test_week_walks_back_from_the_monday_up_to_five_days():
    # 2025-01-07 is a Tuesday: week_start is Monday 20250106; Monday has no data, Tuesday does.
    client = _StubClient(
        _payload(*_ROWS, stat="FAIL", date="20250106"),
        _payload(*_ROWS, date="20250107"),
    )
    mcp, _ = _register(client)
    out = _fn(mcp, TOOL_NAME)(date="20250107", period="week")
    assert out == _DAY_OUT  # the Tuesday report's own rendering
    params = [c[1]["params"] for c in client.calls]
    assert params == [
        {"response": "json", "type": "week", "weekDate": "20250106"},
        {"response": "json", "type": "week", "weekDate": "20250107"},
    ]


def test_week_without_a_date_anchors_on_the_latest_day():
    client = _StubClient(_payload(*_ROWS, date="20250103"), _payload(*_ROWS, date="20250106"))
    mcp, _ = _register(client)
    _fn(mcp, TOOL_NAME)(period="week")
    params = [c[1]["params"] for c in client.calls]
    assert params[0] == {"response": "json", "type": "day"}
    assert params[1] == {"response": "json", "type": "week", "weekDate": "20241230"}  # that week's Monday (2025-01-03 is a Friday)


def test_week_walk_back_exhaustion_reports_the_given_date():
    mcp, _ = _register(_StubClient(_payload(*_ROWS, stat="FAIL")))
    assert _fn(mcp, TOOL_NAME)(date="20250106", period="week") == (
        "查無 20250106 的三大法人買賣金額統計（週），請確認該日期為交易日（非假日或週末）"
    )


def test_day_failure_names_the_period_and_the_date():
    mcp, _ = _register(_StubClient(_payload(*_ROWS, stat="FAIL")))
    assert _fn(mcp, TOOL_NAME)(date="20250103") == (
        "查無 20250103 的三大法人買賣金額統計（日），請確認該日期為交易日（非假日或週末）"
    )


def test_failure_without_a_date_says_latest_trading_day():
    mcp, _ = _register(_StubClient(_payload(*_ROWS, stat="FAIL")))
    assert _fn(mcp, TOOL_NAME)() == (
        "查無 最新交易日 的三大法人買賣金額統計（日），請確認該日期為交易日（非假日或週末）"
    )


def test_week_or_month_without_the_latest_day_has_its_own_message():
    mcp, _ = _register(_StubClient(_payload(stat="FAIL")))
    assert _fn(mcp, TOOL_NAME)(period="week") == "查無最新交易日的三大法人買賣金額統計"
    mcp, _ = _register(_StubClient(_payload(stat="FAIL")))
    assert _fn(mcp, TOOL_NAME)(period="month") == "查無最新交易日的三大法人買賣金額統計"


def test_month_failure_names_the_period():
    mcp, _ = _register(_StubClient(_payload(*_ROWS, stat="FAIL")))
    assert _fn(mcp, TOOL_NAME)(date="20250115", period="month") == (
        "查無 20250115 的三大法人買賣金額統計（月），請確認該日期為交易日（非假日或週末）"
    )
