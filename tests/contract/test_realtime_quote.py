"""Contract tests for the realtime quote tool group (D10, node ``bawan.marketdata.realtime-quote``).

Offline: no MCP server process, no live MIS. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects tool names and source tags); the
render path runs against a replay client and, end to end, a scripted local server
(``tests.helpers.scripted_server``). Verifies the faithful port of
``TWSEMCPServer/tools/realtime/stock_info.py`` — fetch+parse (tse_ prefix, placeholder filtering,
otc_ retry for misses) is delegated to the B7 MIS client ``bawan.sources.mis.stock_info``.
"""

import json
from pathlib import Path

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

import bawan.sources.mis.stock_info as mis_stock_info
from bawan.market_data.realtime import register_tools
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.registry import RegisteredTools, ToolRegistrar, source_tags
from bawan.sources.mis.stock_info import MIS_URL
from tests.helpers import scripted_server

STOCK_MODULE = "bawan.market_data.realtime.stock_info"
FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "mis"


def _fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class _StubClient:
    def fetch_json(self, url, params=None, **kwargs):  # pragma: no cover - registration never fetches
        raise AssertionError("registration must not fetch")


class _ReplayClient:
    """Stands in for the client: records ``fetch_json`` calls, replies with queued bodies in order."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    def fetch_json(self, url, params=None, **kwargs):
        self.calls.append((url, params))
        return self.responses.pop(0)


class _CaptureRegistrar:
    """Stands in for the ToolRegistrar, capturing the tool function for direct synchronous calls."""

    def __init__(self):
        self.tools = {}

    def tool(self, fn):
        self.tools[fn.__name__] = fn
        return fn


def _register(client):
    capture = _CaptureRegistrar()
    register_tools(capture, client=client)
    return capture.tools


# --- register_tools wiring (EARS: registration) ---


def test_register_tools_registers_exactly_one():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=source_tags(STOCK_MODULE), registered=registered)
    register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == {"get_realtime_quote"}
    assert registered.tags["get_realtime_quote"] == frozenset({"twse", "tpex"})


# --- guard (EARS: input validation) ---


def test_empty_stock_nos_raises_tool_error():
    tool = _register(_StubClient())["get_realtime_quote"]
    with pytest.raises(ToolError, match="請提供至少一個股票代號"):
        tool([])


# --- render path over the B7 client (fixture-driven) ---


def test_tse_quote_renders_full_line():
    client = _ReplayClient(_fixture("get_stock_info_tse.json"))
    tool = _register(client)["get_realtime_quote"]
    out = tool(["2330"])
    # The placeholder row (c="") is filtered by the B7 client, so the header counts 1.
    assert out.splitlines()[0] == "【即時報價】（共 1 支）"
    assert (
        "2330 台積電 [上市] | 成交: 2440.00 | 開: 2395.00 | 高: 2440.00 | 低: 2390.00 | "
        "昨收: 2395.00 | 量: 31855張 | 漲跌: +45.00 (+1.88%) | "
        "漲停: 2634.00 | 跌停: 2156.00 | 20261001 13:30:00"
    ) in out
    assert "賣五檔: 2440.5(1000張) / 2441.0(2000張) / 2441.5(1500張)" in out
    assert "買五檔: 2440.0(1500張) / 2439.5(800張) / 2439.0(1200張)" in out
    assert client.calls == [(MIS_URL, {"ex_ch": "tse_2330.tw", "json": 1, "delay": 0})]


def test_otc_retry_merges_missing_codes():
    client = _ReplayClient(
        _fixture("get_stock_info_tse.json"), _fixture("get_stock_info_otc.json")
    )
    tool = _register(client)["get_realtime_quote"]
    out = tool(["2330", "6547"])
    assert out.splitlines()[0] == "【即時報價】（共 2 支）"
    assert "2330 台積電 [上市]" in out
    assert (
        "6547 高端疫苗 [上櫃] | 成交: 55.40 | 開: 55.00 | 高: 56.20 | 低: 54.80 | "
        "昨收: 55.10 | 量: 2140張 | 漲跌: +0.30 (+0.54%) | "
        "漲停: 59.80 | 跌停: 51.00 | 20261001 13:30:00"
    ) in out
    assert "賣五檔: 55.5(300張) / 55.6(200張)" in out
    assert "買五檔: 55.4(400張) / 55.3(500張)" in out
    assert client.calls[0] == (MIS_URL, {"ex_ch": "tse_2330.tw|tse_6547.tw", "json": 1, "delay": 0})
    assert client.calls[1] == (MIS_URL, {"ex_ch": "otc_6547.tw", "json": 1, "delay": 0})


def test_change_below_prev_close_has_no_plus_sign():
    item = {
        "c": "2317", "n": "台積電", "z": "2390.00", "y": "2395.00",
        "o": "-", "h": "-", "l": "-", "u": "-", "w": "-", "v": "-",
        "t": "13:30:00", "d": "20261001", "a": "", "b": "", "f": "", "g": "", "ex": "tse",
    }
    tool = _register(_ReplayClient({"msgArray": [item]}))["get_realtime_quote"]
    out = tool(["2317"])
    assert "漲跌: -5.00 (-0.21%)" in out
    assert "賣五檔" not in out and "買五檔" not in out


def test_no_quote_returns_message():
    # Both the tse_ pass and the otc_ retry come back empty -> the reference's 查無 message.
    tool = _register(_ReplayClient({"msgArray": []}, {"msgArray": []}))["get_realtime_quote"]
    assert tool(["9999"]) == "查無 9999 的即時報價資料"


# --- end-to-end: real TWSEAPIClient + scripted MIS server ---


def test_render_path_end_to_end_over_real_http_client(monkeypatch):
    tse = _fixture("get_stock_info_tse.json")
    otc = _fixture("get_stock_info_otc.json")
    with scripted_server(
        (200, json.dumps(tse).encode(), "application/json"),
        (200, json.dumps(otc).encode(), "application/json"),
    ) as (base, _srv):
        monkeypatch.setattr(mis_stock_info, "MIS_URL", f"{base}/stock/api/getStockInfo.jsp")
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tool = _register(client)["get_realtime_quote"]
        out = tool(["2330", "6547"])
        assert out.splitlines()[0] == "【即時報價】（共 2 支）"
        assert "2330 台積電 [上市]" in out
        assert "6547 高端疫苗 [上櫃]" in out
        assert "漲跌: +45.00 (+1.88%)" in out
        assert "漲跌: +0.30 (+0.54%)" in out
