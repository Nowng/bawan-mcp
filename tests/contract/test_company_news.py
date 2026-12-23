"""Contract tests for the company news tools (D2, node ``bawan.marketdata.company-news``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the render path
runs against a scripted local server (``tests.helpers.scripted_server``). Verifies the faithful
port of ``TWSEMCPServer/tools/company/news.py``.
"""

import json

from fastmcp import FastMCP

from bawan.market_data.company import news
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from tests.helpers import scripted_server


class _StubClient:
    def fetch_data(self, endpoint, **kwargs):
        return []


class _CaptureRegistrar:
    """Duck-typed ``mcp`` that keeps each decorated tool function under its name."""

    def __init__(self):
        self.tools = {}

    def tool(self, fn):
        self.tools[fn.__name__] = fn
        return fn


# --- register_tools wiring ---


def test_register_tools_registers_exactly_two():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    news.register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == {"get_twse_news", "get_twse_events"}


def _register(client):
    registrar = _CaptureRegistrar()
    news.register_tools(registrar, client=client)
    return registrar.tools


# --- get_twse_news: ROC date-range filter ---


def test_news_filters_items_by_date_range():
    # Items are dated in ROC (1150915 = 2026-09-15); the inputs are Gregorian YYYYMMDD.
    body = json.dumps([
        {"Date": "1150915", "Title": "中秋佳氣"},   # 2026-09-15: in range
        {"Date": "1150820", "Title": "八月消息"},   # 2026-08-20: before the range
        {"Date": "1151003", "Title": "十月消息"},   # 2026-10-03: after the range
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_twse_news"](start_date="20260901", end_date="20260930")
    assert "中秋佳氣" in out
    assert "八月消息" not in out
    assert "十月消息" not in out


def test_news_start_only_extends_to_month_end():
    # start-only -> end defaults to the last day of that month (the Gregorian year decides
    # leap years; 2026-02 has 28 days).
    body = json.dumps([
        {"Date": "1150228", "Title": "二月末日"},   # 2026-02-28: included
        {"Date": "1150301", "Title": "三月首日"},   # 2026-03-01: excluded
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_twse_news"](start_date="20260201")
    assert "二月末日" in out
    assert "三月首日" not in out


def test_news_empty_returns_empty_string():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_twse_news"](start_date="20260901", end_date="20260930")
    assert out == ""


# --- get_twse_events ---


def test_events_top_caps_output():
    body = json.dumps([{"Title": f"活動{i}"} for i in range(5)]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_twse_events"](top=2)
    assert "活動0" in out
    assert "活動1" in out
    assert "活動2" not in out


def test_events_top_zero_returns_all():
    body = json.dumps([{"Title": f"活動{i}"} for i in range(5)]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_twse_events"](top=0)
    for i in range(5):
        assert f"活動{i}" in out


def test_events_empty_returns_empty_string():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        assert tools["get_twse_events"]() == ""
