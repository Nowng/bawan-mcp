"""Contract tests for ``get_pe_river_chart`` (P2 Task 1, node ``bawan.market_data.river-chart-tool``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP``; the happy/error paths run the captured tool function
against a monkeypatched ``PriceHistoryAdapter`` and ``valuation_ratios`` fetcher.
"""


import pandas as pd
import pytest
from fastmcp import FastMCP

from bawan.market_data.market import valuation_river
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.twse.bwibbu_d import Valuation, ValuationReport

TOOL_NAME = "get_pe_river_chart"


class _CaptureRegistrar:
    """Duck-typed ``mcp`` that keeps each decorated tool function under its name."""

    def __init__(self):
        self.tools = {}

    def tool(self, fn=None, **kwargs):
        if fn is None:
            return lambda f: self._add(f)
        return self._add(fn)

    def _add(self, fn):
        self.tools[fn.__name__] = fn
        return fn


def _fake_frame(days: int) -> pd.DataFrame:
    idx = pd.bdate_range("2024-01-02", periods=days)
    close = [100.0 + i for i in range(days)]
    return pd.DataFrame(
        {"Open": close, "High": close, "Low": close, "Close": close, "Volume": [1000] * days},
        index=pd.DatetimeIndex(idx),
    )


def _patch_sources(monkeypatch, days: int = 120, per_map: dict | None = None):
    """Patch the adapter and the BWIBBU_d fetcher used by the tool shell."""

    class _FakeAdapter:
        def __init__(self, client):
            self.client = client

        async def get_price_history(self, symbol, start, end):
            return _fake_frame(days)

    def _fake_valuation_ratios(client, date=""):
        per = per_map or {}
        valuations = [
            Valuation(code="2330", name="台積電", close=None, dividend_yield=None,
                      dividend_year="114", pe=per.get(date), pb=None, fiscal="115/2"),
        ]
        return ValuationReport(stat="OK", date=date, title="t", valuations=valuations)

    monkeypatch.setattr(valuation_river, "PriceHistoryAdapter", _FakeAdapter)
    monkeypatch.setattr(valuation_river, "valuation_ratios", _fake_valuation_ratios)


# --- registration ---


async def test_tool_registered_with_read_only_and_tags():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse", "tpex"}), registered=registered)
    valuation_river.register_tools(registrar, client=None)
    assert TOOL_NAME in set(registered.tags)
    tool = next(t for t in await mcp.list_tools() if t.name == TOOL_NAME)
    annotations = tool.annotations
    assert annotations.read_only_hint is True
    assert annotations.destructive_hint is False
    assert annotations.idempotent_hint is True


def test_capture_registrar_receives_tool():
    cap = _CaptureRegistrar()
    valuation_river.register_tools(cap, client=object())
    assert TOOL_NAME in cap.tools


# --- error contract (P1 慣例：回 dict、例外不 raise) ---


@pytest.mark.asyncio
async def test_invalid_symbol_returns_error_dict(monkeypatch):
    _patch_sources(monkeypatch)
    cap = _CaptureRegistrar()
    valuation_river.register_tools(cap, client=object())
    result = await cap.tools[TOOL_NAME]("abc")
    assert result["status"] == "error"
    assert "四位數字" in result["error"]


@pytest.mark.asyncio
async def test_no_price_history_returns_error_dict(monkeypatch):
    _patch_sources(monkeypatch, days=0)
    cap = _CaptureRegistrar()
    valuation_river.register_tools(cap, client=object())
    result = await cap.tools[TOOL_NAME]("2330")
    assert result["status"] == "error"
    assert "價格歷史" in result["error"]


@pytest.mark.asyncio
async def test_too_few_samples_returns_error_dict(monkeypatch):
    # 30 個交易日 → 抽樣 6 點 < 20 門檻
    _patch_sources(monkeypatch, days=30)
    cap = _CaptureRegistrar()
    valuation_river.register_tools(cap, client=object())
    result = await cap.tools[TOOL_NAME]("2330")
    assert result["status"] == "error"
    assert "samples too few" in result["error"]


# --- happy path ---


@pytest.mark.asyncio
async def test_success_shape(monkeypatch):
    # 120 個交易日 → 抽樣 24 點；per 線性上升 10..33
    per_map = {}
    days = 120
    idx = pd.bdate_range("2024-01-02", periods=days)
    for i in idx:
        per_map[i.strftime("%Y%m%d")] = round(10.0 + i.toordinal() * 0.1, 2)
    _patch_sources(monkeypatch, days=days, per_map=per_map)
    cap = _CaptureRegistrar()
    valuation_river.register_tools(cap, client=object())
    result = await cap.tools[TOOL_NAME]("2330", years=1)
    assert result["status"] == "success"
    assert result["symbol"] == "2330"
    assert result["sample_count"] == 24
    assert len(result["bands"]) == 5
    assert {b["percentile"] for b in result["bands"]} == {5, 25, 50, 75, 95}
    assert len(result["history"]) == 24
    assert {"date", "per", "close"} <= set(result["history"][0])
    assert result["current"]["position"] in {
        "below_p5", "p5_p25", "p25_p50", "p50_p75", "p75_p95", "above_p95"
    }
    assert result["current"]["verdict"] in {"偏低", "合理", "偏高"}
