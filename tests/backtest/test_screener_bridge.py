"""Unit tests for the screener→backtest bridge (P1 roadmap Task 4).

Pure orchestration: both services are injected (fakes here), no DB, no
vectorbt. Covers the plan's bridge contract: screen enum validation, universe
assembly + truncation, per-symbol failure isolation, hand-computed aggregate
statistics, stale-snapshot warnings, and the ruling-8 strategy_params key gate.
"""

from types import SimpleNamespace

import pytest

from bawan.backtest import service_screener_bridge as bridge


def make_result(symbol: str, date_analyzed: str = "2026-12-24") -> SimpleNamespace:
    return SimpleNamespace(symbol=symbol, date_analyzed=date_analyzed)


class FakeScreeningService:
    """ deliberately ignores `limit` — simulates a service returning more than
    requested so the bridge's defensive truncation is exercised. """

    def __init__(self, results):
        self._results = list(results)
        self.calls = []

    async def get_bullish(self, limit=None):
        self.calls.append(("bullish", limit))
        return list(self._results)

    async def get_bearish(self, limit=None):
        self.calls.append(("bearish", limit))
        return list(self._results)

    async def get_by_criteria(self, criteria, limit=None):
        self.calls.append(("criteria", criteria, limit))
        return list(self._results)


class FakeBacktestService:
    def __init__(self, metrics_by_symbol=None, fail_symbols=()):
        self._metrics = metrics_by_symbol or {}
        self._fail = set(fail_symbols)
        self.calls = []

    async def run_backtest(self, symbol, strategy="sma_cross", start_date=None,
                           end_date=None, **params):
        self.calls.append((symbol, strategy, start_date, end_date, params))
        if symbol in self._fail:
            raise RuntimeError(f"boom {symbol}")
        metrics = self._metrics.get(
            symbol,
            SimpleNamespace(
                total_return=0.0,
                sharpe_ratio=0.0,
                max_drawdown=0.0,
                win_rate=0.0,
                total_trades=0,
            ),
        )
        return SimpleNamespace(metrics=metrics)


async def run_bridge(screening=None, backtest=None, **kwargs):
    kwargs.setdefault("screen", "bullish")
    kwargs.setdefault("strategy", "sma_cross")
    kwargs.setdefault("strategy_params", None)
    kwargs.setdefault("filters", None)
    kwargs.setdefault("start_date", None)
    kwargs.setdefault("end_date", None)
    kwargs.setdefault("max_symbols", 20)
    return await bridge.run_screener_backtests(
        screening or FakeScreeningService([]),
        backtest or FakeBacktestService(),
        **kwargs,
    )


# -- screen enum ------------------------------------------------------------


async def test_bullish_screen_uses_get_bullish_with_limit():
    screening = FakeScreeningService([make_result("2330")])
    out = await run_bridge(screening=screening)
    assert out["status"] == "success"
    assert screening.calls == [("bullish", 20)]


async def test_bearish_screen_uses_get_bearish():
    screening = FakeScreeningService([make_result("2317")])
    out = await run_bridge(screening=screening, screen="bearish")
    assert out["status"] == "success"
    assert screening.calls[0][0] == "bearish"


async def test_custom_screen_uses_criteria_with_filters():
    screening = FakeScreeningService([make_result("2454")])
    out = await run_bridge(
        screening=screening,
        screen="custom",
        filters={"min_combined_score": 70, "max_price": 500.0},
    )
    assert out["status"] == "success"
    kind, criteria, limit = screening.calls[0]
    assert kind == "criteria"
    assert criteria.min_combined_score == 70
    assert criteria.max_price == 500.0
    assert limit == 20


async def test_unknown_screen_rejected():
    out = await run_bridge(screen="bogus")
    assert out["status"] == "error"
    assert "bogus" in out["error"]


# -- ruling 8: strategy_params key gate -------------------------------------


async def test_unknown_strategy_param_key_rejected():
    out = await run_bridge(strategy_params={"fast_period": 5, "bogus_key": 1})
    assert out["status"] == "error"
    assert "bogus_key" in out["error"]


async def test_valid_strategy_param_keys_pass_through():
    backtest = FakeBacktestService()
    screening = FakeScreeningService([make_result("2330")])
    out = await run_bridge(
        screening=screening,
        backtest=backtest,
        strategy_params={"fast_period": 5, "slow_period": 20},
    )
    assert out["status"] == "success"
    assert backtest.calls[0][4] == {"fast_period": 5, "slow_period": 20}


# -- universe assembly / truncation ------------------------------------------


async def test_truncation_flags_and_caps_universe():
    screening = FakeScreeningService(
        [make_result(f"{1000 + i}") for i in range(5)]
    )
    out = await run_bridge(screening=screening, max_symbols=3)
    assert out["status"] == "success"
    assert out["truncated"] is True
    assert len(out["universe"]) == 3


async def test_no_truncation_when_within_limit():
    screening = FakeScreeningService([make_result("2330"), make_result("2317")])
    out = await run_bridge(screening=screening, max_symbols=20)
    assert out["truncated"] is False


async def test_empty_universe_success_with_hint():
    out = await run_bridge(screening=FakeScreeningService([]))
    assert out["status"] == "success"
    assert out["universe"] == []
    assert out["results"] == []
    assert out["aggregate"] is None
    assert out["warnings"], "empty universe must carry a hint"


# -- per-symbol failure isolation ---------------------------------------------


async def test_per_symbol_failure_isolated_others_continue():
    screening = FakeScreeningService(
        [make_result("2330"), make_result("2317"), make_result("2454")]
    )
    backtest = FakeBacktestService(fail_symbols={"2317"})
    out = await run_bridge(screening=screening, backtest=backtest)
    assert out["status"] == "success"
    statuses = {r["symbol"]: r["status"] for r in out["results"]}
    assert statuses == {"2330": "success", "2317": "error", "2454": "success"}
    failed = next(r for r in out["results"] if r["symbol"] == "2317")
    assert "boom 2317" in failed["error"]


# -- hand-computed aggregate ---------------------------------------------------


async def test_aggregate_statistics_hand_computed():
    screening = FakeScreeningService(
        [make_result("A"), make_result("B"), make_result("C")]
    )
    backtest = FakeBacktestService(
        metrics_by_symbol={
            "A": SimpleNamespace(total_return=0.10, sharpe_ratio=1.0,
                                 max_drawdown=-0.05, win_rate=0.6, total_trades=10),
            "B": SimpleNamespace(total_return=-0.20, sharpe_ratio=0.5,
                                 max_drawdown=-0.30, win_rate=0.4, total_trades=8),
            "C": SimpleNamespace(total_return=0.30, sharpe_ratio=2.0,
                                 max_drawdown=-0.10, win_rate=0.7, total_trades=12),
        }
    )
    out = await run_bridge(screening=screening, backtest=backtest)
    agg = out["aggregate"]
    assert agg["count"] == 3
    assert agg["avg_total_return"] == pytest.approx((0.10 - 0.20 + 0.30) / 3)
    assert agg["median_total_return"] == pytest.approx(0.10)
    assert agg["win_rate"] == pytest.approx(2 / 3)  # share of positive returns
    assert agg["avg_sharpe_ratio"] == pytest.approx((1.0 + 0.5 + 2.0) / 3)


# -- stale snapshot warning ----------------------------------------------------


async def test_stale_snapshot_warning_contains_date():
    screening = FakeScreeningService([make_result("2330", date_analyzed="2025-12-30")])
    out = await run_bridge(screening=screening, start_date="2026-01-05")
    assert out["status"] == "success"
    assert any("2025-12-30" in w for w in out["warnings"])


async def test_fresh_snapshot_no_warning():
    screening = FakeScreeningService([make_result("2330", date_analyzed="2026-01-10")])
    out = await run_bridge(screening=screening, start_date="2026-01-05")
    assert not any("2026-01-10" in w for w in out["warnings"])


# -- service seam ---------------------------------------------------------------


def test_require_screening_service_raises_when_unconfigured():
    bridge._screening_service = None
    with pytest.raises(RuntimeError, match="configure_screening"):
        bridge.require_screening_service()


def test_configure_screening_roundtrip():
    fake = object()
    bridge.configure_screening(fake)
    try:
        assert bridge.require_screening_service() is fake
    finally:
        bridge.configure_screening(None)
