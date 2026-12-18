"""Tests for the §2A combined portfolio backtest (engine + service + tools).

New feature, not a P3a port: `engine.run_combined_backtest`, `backtest_portfolio`'s
`mode` parameter (default `"combined"` -- a deliberate behavior change; the legacy
independent path is preserved under `mode="independent"`), and the matching tool-layer
parameter.

Sizing semantics are pinned by the Phase 2 golden probe (2026-12-18, vectorbt 1.2.2):
with `fees=0`/`slippage=0`, a single entry at bar `e` and exit at bar `x`, and
`size_type="percent"`/`size=s`, `total_return == s * (close[x]/close[e] - 1)` exactly
-- i.e. `size` is the fraction of *current total equity* deployed per entry
(`cash_sharing=True`), the entry executes at the signal bar's close, and after the
exit the proceeds sit idle in cash. See spec node `bawan.taalgo.combined-portfolio-backtest`
review note.
"""

from datetime import date
from typing import Any

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("vectorbt")
pytest.importorskip("sklearn")

from bawan.backtest import engine
from bawan.backtest.config import BacktestingSettings
from bawan.backtest.service import BacktestingService
from bawan.backtest.types import (
    CombinedBacktestResult,
    CombinedPortfolioBacktestMetrics,
    CombinedPortfolioBacktestResult,
    PortfolioBacktestResult,
)

_ZERO_FEES = BacktestingSettings(initial_capital=10000.0, fees=0.0, slippage=0.0)


def _geo_frames(n: int = 60, entry: int = 5, exit_: int = 40):
    """Deterministic single-symbol geometric close (100 * 1.01**i) plus one-entry/one-exit
    signal frames -- the golden-probe fixture shape."""
    idx = pd.bdate_range("2024-01-01", periods=n)
    close = pd.DataFrame({"A": 100 * 1.01 ** np.arange(n, dtype=float)}, index=idx)
    entries = pd.DataFrame(False, index=idx, columns=["A"])
    exits = pd.DataFrame(False, index=idx, columns=["A"])
    entries.iloc[entry, 0] = True
    exits.iloc[exit_, 0] = True
    return close, entries, exits


def _two_symbol_frames(n: int = 120, seed: int = 7):
    """Deterministic two-symbol OHLCV-style close frames with staggered entry/exit bars."""
    idx = pd.bdate_range("2022-01-03", periods=n)
    rng = np.random.default_rng(seed)
    close = pd.DataFrame(
        100 * np.exp(np.cumsum(rng.normal(0.0004, 0.015, (n, 2)), axis=0)),
        index=idx,
        columns=["A", "B"],
    )
    entries = pd.DataFrame(False, index=idx, columns=["A", "B"])
    exits = pd.DataFrame(False, index=idx, columns=["A", "B"])
    entries.iloc[5, 0] = True
    exits.iloc[100, 0] = True
    entries.iloc[20, 1] = True
    exits.iloc[80, 1] = True
    return close, entries, exits


# ---------------------------------------------------------------------------
# 1. engine.run_combined_backtest
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("size", [1.0, 0.5, 0.1])
def test_golden_percent_sizing_zero_fees(size: float):
    """Golden probe: total_return == size * (close[exit]/close[entry] - 1) exactly."""
    close, entries, exits = _geo_frames()

    result = engine.run_combined_backtest(close, entries, exits, size=size, settings=_ZERO_FEES)

    expected = size * (float(close["A"].iloc[40]) / float(close["A"].iloc[5]) - 1)
    assert isinstance(result, CombinedBacktestResult)
    assert result.total_return == pytest.approx(expected, abs=1e-6)
    assert result.initial_capital == 10000.0
    assert result.total_trades == 1
    assert result.per_symbol_trades == {"A": 1}


def test_total_return_derived_from_joint_equity_curve_not_average():
    """Combined stats come from the joint curve -- provably NOT the per-symbol average
    the independent mode reports."""
    close, entries, exits = _two_symbol_frames()

    result = engine.run_combined_backtest(close, entries, exits, size=0.5)

    curve = list(result.equity_curve.values())
    assert result.total_return == pytest.approx(curve[-1] / result.initial_capital - 1)
    assert result.max_drawdown <= 0.0  # signed convention (0 or negative)

    # Independent per-symbol runs, averaged the legacy way.
    independent_returns = []
    for sym in ("A", "B"):
        frame = pd.DataFrame({"close": close[sym]}, index=close.index)
        single = engine.run_backtest(frame, entries[sym], exits[sym], settings=_ZERO_FEES)
        independent_returns.append(single.metrics.total_return)
    average = sum(independent_returns) / len(independent_returns)
    assert result.total_return != pytest.approx(average, rel=1e-3)


def test_per_symbol_trades_counts_each_column():
    idx = pd.bdate_range("2024-01-01", periods=60)
    close = pd.DataFrame(
        {
            "A": 100 * 1.01 ** np.arange(60, dtype=float),
            "B": 50 * 1.005 ** np.arange(60, dtype=float),
        },
        index=idx,
    )
    entries = pd.DataFrame(False, index=idx, columns=["A", "B"])
    exits = pd.DataFrame(False, index=idx, columns=["A", "B"])
    entries.iloc[5, 0] = True
    exits.iloc[20, 0] = True
    entries.iloc[30, 0] = True
    exits.iloc[50, 0] = True
    entries.iloc[10, 1] = True
    exits.iloc[40, 1] = True

    result = engine.run_combined_backtest(close, entries, exits, size=0.5)

    assert result.per_symbol_trades == {"A": 2, "B": 1}
    assert result.total_trades == 3


def test_rejects_entries_column_mismatch():
    close, entries, exits = _two_symbol_frames()
    entries = entries.iloc[:, :1].copy()  # drop symbol B -> shape/columns mismatch

    with pytest.raises(ValueError, match="same columns"):
        engine.run_combined_backtest(close, entries, exits, size=0.5)


def test_rejects_empty_close():
    idx = pd.bdate_range("2024-01-01", periods=10)
    empty = pd.DataFrame({"A": pd.Series(dtype=float)}, index=idx[:0])
    entries = pd.DataFrame(False, index=idx[:0], columns=["A"])
    exits = pd.DataFrame(False, index=idx[:0], columns=["A"])

    with pytest.raises(ValueError, match="non-empty"):
        engine.run_combined_backtest(empty, entries, exits, size=0.5)


@pytest.mark.parametrize("size", [0.0, -0.5, 1.5])
def test_rejects_out_of_range_size(size: float):
    close, entries, exits = _geo_frames()

    with pytest.raises(ValueError, match=r"size must be in \(0, 1\]"):
        engine.run_combined_backtest(close, entries, exits, size=size)


def test_accepts_nan_close_gaps_when_signals_stay_false():
    """Missing trading days (NaN close) must not break the joint simulation as long as
    no signal fires on them (Review Focus: data-insufficient isolation)."""
    close, entries, exits = _two_symbol_frames(n=120)
    close.iloc[30:40, 1] = np.nan  # B has a 10-day data gap; B's signals avoid it

    result = engine.run_combined_backtest(close, entries, exits, size=0.5)

    assert all(np.isfinite(v) for v in result.equity_curve.values())
    assert result.total_trades == 2


# ---------------------------------------------------------------------------
# 2. service.backtest_portfolio(mode=...)
# ---------------------------------------------------------------------------


class StubMarketData:
    """Async fake matching `MarketDataService.get_price_history`'s surface (same pattern as
    `tests/backtest/test_service.py`'s stub, kept local so this new-feature file stays
    independent of the verbatim-port suites)."""

    def __init__(
        self, frames: dict[str, pd.DataFrame], raise_for: dict[str, Exception] | None = None
    ):
        self._frames = frames
        self._raise_for = raise_for or {}
        self.calls: list[tuple[str, date | None, date | None]] = []

    async def get_price_history(
        self, symbol: str, start: date | None, end: date | None
    ) -> pd.DataFrame | None:
        self.calls.append((symbol, start, end))
        if symbol in self._raise_for:
            raise self._raise_for[symbol]
        return self._frames.get(symbol)


def _stub_frame(n: int = 120, seed: int = 11) -> pd.DataFrame:
    """Deterministic Title-cased OHLCV frame (exercises `_fetch_frame`'s lowercasing)."""
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(start="2022-01-03", periods=n)
    returns = rng.normal(0.0004, 0.015, n)
    close = 100 * np.cumprod(1 + returns)
    open_ = close * rng.uniform(0.99, 1.01, n)
    high = np.maximum(close, open_) * rng.uniform(1.0, 1.02, n)
    low = np.minimum(close, open_) * rng.uniform(0.98, 1.0, n)
    volume = rng.integers(1_000_000, 5_000_000, n)
    return pd.DataFrame(
        {"Open": open_, "High": high, "Low": low, "Close": close, "Volume": volume},
        index=dates,
    )


def _service(market_data: Any) -> BacktestingService:
    return BacktestingService(market_data)


def _stub_frames() -> dict[str, pd.DataFrame]:
    return {"AAPL": _stub_frame(seed=11), "MSFT": _stub_frame(seed=22)}


async def test_default_mode_is_combined():
    service = _service(StubMarketData(_stub_frames()))

    result = await service.backtest_portfolio(["AAPL", "MSFT"], strategy="sma_cross")

    assert isinstance(result, CombinedPortfolioBacktestResult)
    assert isinstance(result.portfolio_metrics, CombinedPortfolioBacktestMetrics)
    assert result.portfolio_metrics.symbols_tested == 2
    assert set(result.portfolio_metrics.per_symbol_trades) <= {"AAPL", "MSFT"}
    assert "combined" in result.summary.lower()
    assert result.failed == []
    assert result.equity_curve


async def test_explicit_independent_mode_preserves_legacy_shape():
    service = _service(StubMarketData(_stub_frames()))

    result = await service.backtest_portfolio(
        ["AAPL", "MSFT"], strategy="sma_cross", mode="independent"
    )

    assert isinstance(result, PortfolioBacktestResult)
    assert hasattr(result.portfolio_metrics, "average_sharpe")


async def test_invalid_mode_raises_before_any_fetch():
    market_data = StubMarketData(_stub_frames())
    service = _service(market_data)

    with pytest.raises(ValueError, match="mode must be"):
        await service.backtest_portfolio(["AAPL", "MSFT"], mode="bogus")

    assert market_data.calls == []  # validated up front, no wasted fetches


async def test_combined_isolates_failed_symbols():
    service = _service(StubMarketData(_stub_frames(), raise_for={"MSFT": RuntimeError("boom")}))

    result = await service.backtest_portfolio(["AAPL", "MSFT"], strategy="sma_cross")

    assert isinstance(result, CombinedPortfolioBacktestResult)
    assert result.portfolio_metrics.symbols_tested == 1
    assert [(f.symbol, "boom" in f.error) for f in result.failed] == [("MSFT", True)]


async def test_combined_raises_when_all_symbols_fail():
    service = _service(
        StubMarketData(
            _stub_frames(),
            raise_for={"AAPL": RuntimeError("a"), "MSFT": RuntimeError("b")},
        )
    )

    with pytest.raises(ValueError, match="No symbols could be backtested"):
        await service.backtest_portfolio(["AAPL", "MSFT"], strategy="sma_cross")


async def test_combined_passes_position_size_to_engine_as_percent_size(monkeypatch):
    captured: dict[str, Any] = {}

    def _spy(close, entries, exits, *, size, settings=None):
        captured["size"] = size
        captured["close"] = close
        captured["entries"] = entries
        captured["exits"] = exits
        idx = close.index
        return CombinedBacktestResult(
            total_return=0.0,
            sharpe_ratio=0.0,
            max_drawdown=0.0,
            total_trades=0,
            per_symbol_trades={},
            equity_curve={str(k): 10000.0 for k in idx},
            drawdown_series={str(k): 0.0 for k in idx},
            start_date=str(idx[0]),
            end_date=str(idx[-1]),
            initial_capital=10000.0,
        )

    monkeypatch.setattr(engine, "run_combined_backtest", _spy)
    service = _service(StubMarketData(_stub_frames()))

    await service.backtest_portfolio(["AAPL", "MSFT"], strategy="sma_cross", position_size=0.25)

    assert captured["size"] == 0.25
    assert isinstance(captured["close"], pd.DataFrame)
    assert list(captured["close"].columns) == ["AAPL", "MSFT"]
    assert captured["entries"].isna().sum().sum() == 0  # signals fully materialized


# ---------------------------------------------------------------------------
# 3. tools.backtesting_backtest_portfolio(mode=...)
# ---------------------------------------------------------------------------


class StubToolsService:
    """Duck-typed stub mirroring `tests/backtest/test_tools.py`'s recording stub."""

    def __init__(self) -> None:
        self.calls: dict[str, tuple[Any, dict[str, Any]]] = {}
        self.raise_on: dict[str, Exception] = {}
        self.result = CombinedPortfolioBacktestResult(
            portfolio_metrics=CombinedPortfolioBacktestMetrics(
                symbols_tested=2,
                total_return=0.05,
                sharpe=1.0,
                max_drawdown=-0.02,
                total_trades=2,
                per_symbol_trades={"AAPL": 1, "MSFT": 1},
            ),
            equity_curve={"2022-01-03": 10000.0, "2022-06-28": 10500.0},
            summary="Combined portfolio backtest of 2 symbols with sma_cross strategy",
            failed=[],
        )

    async def backtest_portfolio(self, symbols, **kwargs):
        self.calls["backtest_portfolio"] = (symbols, kwargs)
        if "backtest_portfolio" in self.raise_on:
            raise self.raise_on["backtest_portfolio"]
        return self.result


async def test_tool_defaults_mode_to_combined():
    from bawan.backtest import tools

    stub = StubToolsService()
    tools.configure(stub)
    try:
        await tools.backtesting_backtest_portfolio(["AAPL", "MSFT"])
        _symbols, kwargs = stub.calls["backtest_portfolio"]
        assert kwargs.get("mode") == "combined"
    finally:
        tools.configure(None)


async def test_tool_passes_explicit_mode_through():
    from bawan.backtest import tools

    stub = StubToolsService()
    tools.configure(stub)
    try:
        await tools.backtesting_backtest_portfolio(["AAPL", "MSFT"], mode="independent")
        _symbols, kwargs = stub.calls["backtest_portfolio"]
        assert kwargs.get("mode") == "independent"
    finally:
        tools.configure(None)


async def test_tool_converts_invalid_mode_to_error_payload():
    from bawan.backtest import tools

    stub = StubToolsService()
    stub.raise_on["backtest_portfolio"] = ValueError(
        "mode must be 'combined' or 'independent', got 'bogus'"
    )
    tools.configure(stub)
    try:
        result = await tools.backtesting_backtest_portfolio(["AAPL"], mode="bogus")
        assert result["status"] == "error"
        assert "mode must be" in result["error"]
    finally:
        tools.configure(None)
