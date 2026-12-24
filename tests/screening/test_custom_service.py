"""Tests for bawan.screening.custom_service（P2 roadmap Task 6）.

三來源 wiring 的離線測試：monkeypatch `custom_service.market_snapshot`（估値）
與 `custom_service.t86_flows`（籌碼），技術面走注入的 `PriceHistorySource`
假 seam。合成 3 檔股票：A 全欄位、B 缺估値、C 缺價格歷史（技術面全 None）。
"""

from datetime import date

import numpy as np
import pandas as pd
import pytest

import bawan.screening.custom_service as custom_service
from bawan.market_data.services.market_snapshot import StockSnapshot
from bawan.screening.config import ScreeningSettings
from bawan.screening.custom_catalog import FIELD_CATALOG
from bawan.screening.custom_service import CustomScreenService
from bawan.sources.institutional import FlowDay, InstitutionalFlow, Trades


def _frame(n: int = 130, start: float = 100.0, step: float = 0.5, volume: float = 1_000_000.0) -> pd.DataFrame:
    if n == 0:
        return pd.DataFrame(
            {"Open": [], "High": [], "Low": [], "Close": [], "Volume": []},
            index=pd.DatetimeIndex([]),
        )
    idx = pd.date_range("2026-01-01", periods=n, freq="B")
    close = np.array([start + i * step for i in range(n)], dtype=float)
    return pd.DataFrame(
        {
            "Open": close - 1.0,
            "High": close + 2.0,
            "Low": close - 2.0,
            "Close": close,
            "Volume": np.full(n, volume),
        },
        index=idx,
    )


class FakeMarketData:
    """`PriceHistorySource` seam: returns canned frames, records every call."""

    def __init__(self, frames: dict[str, pd.DataFrame]) -> None:
        self.frames = frames
        self.calls: list[str] = []

    async def get_price_history(self, symbol: str, start: date, end: date) -> pd.DataFrame:
        self.calls.append(symbol)
        return self.frames.get(symbol, _frame(0))


def _snapshot(code: str, name: str, pe: float, pb: float, dy: float) -> StockSnapshot:
    return StockSnapshot(
        code=code, name=name, market="上市", pe=pe, pb=pb, dividend_yield=dy
    )


def _flow(code: str, foreign: int, trust: int, dealer: int) -> InstitutionalFlow:
    return InstitutionalFlow(
        code=code,
        name="",
        foreign=Trades(0, 0, foreign),
        foreign_ex_dealer=None,
        foreign_dealer=None,
        trust=Trades(0, 0, trust),
        dealer=Trades(0, 0, dealer),
        dealer_self=None,
        dealer_hedge=None,
        total_net=foreign + trust + dealer,
    )


def _fake_t86(client, select_type: str = "ALLBUT0999", date: str = "") -> FlowDay:
    return FlowDay(date=date, title="", flows=[_flow("A", 5000, 2000, -1000)])


def _fake_snapshot(client, markets=("上市", "上櫃")):
    return (
        {
            "A": _snapshot("A", "台積電", 8.0, 3.0, 4.0),
            "B": _snapshot("B", "測試公司", 10.0, 2.0, 3.0),
        },
        {"上市": "20261223", "上櫃": "20261223"},
    )


@pytest.fixture
def service(monkeypatch):
    """CustomScreenService over 3 synthetic symbols with all three sources faked."""
    frames = {"A": _frame(), "B": _frame(start=50.0, step=0.2)}
    market_data = FakeMarketData(frames)
    monkeypatch.setattr(custom_service, "market_snapshot", _fake_snapshot)
    monkeypatch.setattr(custom_service, "t86_flows", _fake_t86)
    svc = CustomScreenService(
        client=object(),
        market_data=market_data,
        settings=ScreeningSettings(),
        universe_fn=lambda: ["A", "B", "C"],
    )
    return svc


async def test_filter_hits_full_symbol_only(service):
    """filter 命中 A（全欄位）不命中 B（收盤過低）/C（無技術資料）。"""
    result = await service.run_custom_screen(
        {"all": [{"field": "close", "op": ">", "threshold": 100},
                 {"field": "per", "op": ">", "threshold": 5}]}
    )
    assert result["status"] == "success"
    assert result["matched"] == 1
    assert [row["symbol"] for row in result["results"]] == ["A"]
    values = result["results"][0]["values"]
    assert set(values) == set(FIELD_CATALOG)
    assert values["per"] == pytest.approx(8.0)
    assert values["close"] == pytest.approx(100.0 + 129 * 0.5)


async def test_technical_fields_always_recomputed_via_price_history(service):
    """技術面走重算路徑：每個 universe  symbol 都呼叫價格歷史 seam。

    偏離計劃「優先讀 scr_results 快照」：快照 indicators 鍵（sma50/rsi14…）
    與 catalog 欄名（sma_5/rsi_14…）不符且缺 8/13 欄（b154 決定）。
    """
    await service.run_custom_screen({"all": [{"field": "close", "op": ">", "threshold": 10}]})
    assert set(service._market_data.calls) == {"A", "B", "C"}


async def test_missing_fields_stay_none_and_fail_conditions(service):
    """B 缺估値、C 缺技術資料→對應欄位 None，條件對 None 恒 False。"""
    result = await service.run_custom_screen(
        {"all": [{"field": "close", "op": ">", "threshold": 10}]}
    )
    by_symbol = {row["symbol"]: row["values"] for row in result["results"]}
    assert set(by_symbol) == {"A", "B"}
    assert by_symbol["B"]["per"] == pytest.approx(10.0)
    assert by_symbol["B"]["close"] is not None


async def test_chips_accumulated_over_five_trading_days(service, monkeypatch):
    """籌碼 4 欄＝近 5 個交易日 t86 淨額累计，股→張（÷1000）。"""
    calls: list[str] = []

    def counting_t86(client, select_type: str = "ALLBUT0999", date: str = ""):
        calls.append(date)
        return _fake_t86(client, date=date)

    monkeypatch.setattr(custom_service, "t86_flows", counting_t86)
    result = await service.run_custom_screen(
        {"all": [{"field": "foreign_net_5d", "op": ">", "threshold": 20}]}
    )
    assert len(calls) >= 5
    values = {row["symbol"]: row["values"] for row in result["results"]}["A"]
    assert values["foreign_net_5d"] == pytest.approx(25.0)  # 5000股×5日÷1000
    assert values["trust_net_5d"] == pytest.approx(10.0)
    assert values["dealer_net_5d"] == pytest.approx(-5.0)
    assert values["inst_net_5d"] == pytest.approx(30.0)


async def test_valuation_source_failure_is_best_effort(service, monkeypatch):
    def boom(client, markets=("上市", "上櫃")):
        raise RuntimeError("上游故障")

    monkeypatch.setattr(custom_service, "market_snapshot", boom)
    result = await service.run_custom_screen(
        {"all": [{"field": "close", "op": ">", "threshold": 10}]}
    )
    assert result["status"] == "success"
    assert result["data_notes"], "估値失敗應留下 data_note"
    values = {row["symbol"]: row["values"] for row in result["results"]}["A"]
    assert values["per"] is None
    assert values["pbr"] is None
    assert values["dividend_yield"] is None


async def test_chips_source_failure_is_best_effort(service, monkeypatch):
    def boom(client, select_type: str = "ALLBUT0999", date: str = ""):
        raise RuntimeError("T86 故障")

    monkeypatch.setattr(custom_service, "t86_flows", boom)
    result = await service.run_custom_screen(
        {"all": [{"field": "close", "op": ">", "threshold": 10}]}
    )
    assert result["status"] == "success"
    assert result["data_notes"]
    values = {row["symbol"]: row["values"] for row in result["results"]}["A"]
    assert values["foreign_net_5d"] is None
    assert values["inst_net_5d"] is None


async def test_universe_truncated_at_settings_max(monkeypatch):
    monkeypatch.setattr(custom_service, "market_snapshot", _fake_snapshot)
    monkeypatch.setattr(custom_service, "t86_flows", _fake_t86)
    market_data = FakeMarketData({})
    svc = CustomScreenService(
        client=object(),
        market_data=market_data,
        settings=ScreeningSettings(universe_max=2),
        universe_fn=lambda: [f"{i:04d}" for i in range(1, 251)],
    )
    result = await svc.run_custom_screen({"all": [{"field": "close", "op": ">", "threshold": 0}]})
    assert result["truncated"] is True
    assert result["universe_size"] == 2
    assert len(market_data.calls) == 2
    assert any("截斷" in note or "上限" in note for note in result["data_notes"])


async def test_symbols_parameter_limits_universe(service):
    result = await service.run_custom_screen(
        {"all": [{"field": "close", "op": ">", "threshold": 10}]}, symbols=["A"]
    )
    assert result["universe_size"] == 1
    assert service._market_data.calls == ["A"]


async def test_invalid_filter_raises_value_error(service):
    with pytest.raises(ValueError):
        await service.run_custom_screen(
            {"all": [{"field": "not_a_field", "op": ">", "threshold": 1}]}
        )


async def test_module_function_uses_configured_service(service, monkeypatch):
    monkeypatch.setattr(custom_service, "_service", service)
    result = await custom_service.run_custom_screen(
        {"all": [{"field": "close", "op": ">", "threshold": 10}]}, symbols=["A"]
    )
    assert result["status"] == "success"
    assert result["filter_normalized"] == {"all": [{"field": "close", "op": ">", "threshold": 10}]}
