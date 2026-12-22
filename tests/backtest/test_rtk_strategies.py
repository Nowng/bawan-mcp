"""Task 2 (rtk A2/A3): stochastic_cross + bbands_breakout — templates, signal
branches, parser branches, catalog filtering + categories.

Signal semantics ported from parallel-rtk `src/parallel_rtk/strategies.py`
(S3 `bbands_breakout`, S7 `stochastic_cross`, helpers `_crossed_above` /
`_crossed_below` / `_hold_state`) and the M4-031 stochastic formula from
rtk `indicators.py`. Synthetic-price constructions were probed to fire the
documented events (bbands: entry bar 40 / exit bar 45; stochastic: entry bar
29 / exit bar 75) — hold-state transitions keep entries/exits mutually
exclusive and single-fire per phase.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
import vectorbt as vbt

from bawan.backtest.service import BacktestingService
from bawan.backtest.strategies import signals, templates
from bawan.backtest.strategies.parser import StrategyParser


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _idx(n: int) -> pd.DatetimeIndex:
    return pd.date_range("2020-01-01", periods=n, freq="B")


def _bbands_frame() -> pd.DataFrame:
    """40 flat bars @100, 5-bar jump @110, 10-bar drop back @100."""
    close = np.array([100.0] * 40 + [110.0] * 5 + [100.0] * 10)
    return pd.DataFrame(
        {"high": close + 0.5, "low": close - 0.5, "close": close}, index=_idx(len(close))
    )


def _stoch_frame() -> pd.DataFrame:
    """40-bar decline 100->70, 5-bar uptick, 30-bar rally, 10-bar dip."""
    n1, n2, n3, n4 = 40, 5, 30, 10
    decline = np.linspace(100.0, 70.0, n1)
    uptick = 70.0 + np.cumsum(np.full(n2, 0.3))
    rally = uptick[-1] + np.cumsum(np.full(n3, 1.6))
    dip = rally[-1] - np.cumsum(np.full(n4, 0.25))[1:]
    close = np.concatenate([decline, uptick, rally, dip])
    return pd.DataFrame(
        {"high": close + 0.5, "low": close - 0.5, "close": close}, index=_idx(len(close))
    )


def _stoch_kd(frame: pd.DataFrame, k_window: int = 14, d_window: int = 3):
    """Recompute %K/%D in-test (rtk M4-031 formula) for condition checks."""
    low, high, close = frame["low"], frame["high"], frame["close"]
    roll_min = low.rolling(k_window, min_periods=k_window).min()
    roll_max = high.rolling(k_window, min_periods=k_window).max()
    percent_k = 100.0 * (close - roll_min) / (roll_max - roll_min)
    percent_d = percent_k.rolling(d_window, min_periods=d_window).mean()
    return percent_k, percent_d


# ---------------------------------------------------------------------------
# ① catalog / templates
# ---------------------------------------------------------------------------

def test_catalog_has_14_templates() -> None:
    assert len(templates.STRATEGY_TEMPLATES) == 14


def test_new_templates_carry_defaults_and_ranges() -> None:
    stochastic = templates.STRATEGY_TEMPLATES["stochastic_cross"]
    bbands = templates.STRATEGY_TEMPLATES["bbands_breakout"]
    for tpl in (stochastic, bbands):
        assert tpl["optimization_ranges"]
        assert set(tpl["optimization_ranges"]) <= set(tpl["parameters"])
        assert tpl["code"].strip()
    # rtk registry defaults (parallel-rtk strategies.py STRATEGIES)
    assert stochastic["parameters"] == {
        "k_window": 14,
        "d_window": 3,
        "oversold": 20.0,
        "overbought": 80.0,
    }
    assert bbands["parameters"] == {"window": 20, "alpha": 2.0}


# ---------------------------------------------------------------------------
# ② signal semantics
# ---------------------------------------------------------------------------

def test_bbands_breakout_signal_semantics() -> None:
    frame = _bbands_frame()
    entries, exits = signals.generate_signals(frame, "bbands_breakout", {})
    close = frame["close"]
    bands = vbt.BBANDS.run(close, window=20, alpha=2.0)
    upper, middle = bands.upper.squeeze(), bands.middle.squeeze()

    assert len(entries) == len(frame) and len(exits) == len(frame)
    assert entries.dtype == bool and exits.dtype == bool
    # warmup: bands are NaN for the first window-1 bars -> no events
    assert not entries.iloc[:19].any()
    assert not exits.iloc[:19].any()
    # the jump at bar 40 fires the entry; the drop-back fires the exit at 45
    assert list(np.where(entries)[0]) == [40]
    assert list(np.where(exits)[0]) == [45]
    # event conditions at the flagged bars
    assert (close > upper)[entries].all()
    assert (close < middle)[exits].all()
    # mutually exclusive (state transitions never emit both)
    assert not (entries & exits).any()


def test_stochastic_cross_signal_semantics() -> None:
    frame = _stoch_frame()
    entries, exits = signals.generate_signals(frame, "stochastic_cross", {})
    percent_k, percent_d = _stoch_kd(frame)

    assert len(entries) == len(frame) and len(exits) == len(frame)
    # warmup: %D is invalid until bar k_window-1 + d_window-1 == 15
    assert not entries.iloc[:15].any()
    assert not exits.iloc[:15].any()
    assert entries.any() and exits.any()
    assert list(np.where(entries)[0]) == [29]
    assert list(np.where(exits)[0]) == [75]
    # entry bar: strict %K/%D upward cross while %K oversold
    entry_cond = (percent_k > percent_d) & (percent_k.shift(1) <= percent_d.shift(1)) & (percent_k < 20.0)
    assert entry_cond[entries].all()
    # exit bar: strict downward cross while %K overbought
    exit_cond = (percent_k < percent_d) & (percent_k.shift(1) >= percent_d.shift(1)) & (percent_k > 80.0)
    assert exit_cond[exits].all()
    assert not (entries & exits).any()


def test_stochastic_zone_validation() -> None:
    frame = _stoch_frame()
    with pytest.raises(ValueError, match="oversold"):
        signals.generate_signals(
            frame, "stochastic_cross", {"oversold": 80.0, "overbought": 20.0}
        )


def test_bbands_alpha_validation() -> None:
    frame = _bbands_frame()
    with pytest.raises(ValueError, match="alpha"):
        signals.generate_signals(frame, "bbands_breakout", {"alpha": 0.0})


def test_stochastic_requires_high_low_columns() -> None:
    frame = _bbands_frame()[["close"]]
    with pytest.raises(ValueError, match="high"):
        signals.generate_signals(frame, "stochastic_cross", {})


# ---------------------------------------------------------------------------
# ③ parser branches
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("description", "expected"),
    [
        ("bbands breakout", "bbands_breakout"),
        ("stochastic cross", "stochastic_cross"),
        # regressions: existing branches keep their matches
        ("Bollinger bands with 20 period and 2.5 std dev", "bollinger"),
        ("breakout channel", "breakout"),
    ],
)
def test_parser_rtk_branches(description: str, expected: str) -> None:
    assert StrategyParser().parse_simple(description)["strategy_type"] == expected


def test_parser_bbands_param_extraction() -> None:
    result = StrategyParser().parse_simple("bbands breakout 20 2.5")
    assert result["strategy_type"] == "bbands_breakout"
    assert result["parameters"]["window"] == 20
    assert result["parameters"]["alpha"] == 2.5


def test_parser_stochastic_param_extraction() -> None:
    result = StrategyParser().parse_simple("stochastic 9 3")
    assert result["strategy_type"] == "stochastic_cross"
    assert result["parameters"]["k_window"] == 9
    assert result["parameters"]["d_window"] == 3


# ---------------------------------------------------------------------------
# ④⑤ catalog filtering + categories
# ---------------------------------------------------------------------------

class _StubMarketData:
    """list_strategies never fetches; any object satisfies the wiring."""


async def test_list_strategies_filter_by_name_and_categories() -> None:
    service = BacktestingService(_StubMarketData())

    catalog = await service.list_strategies()
    assert catalog.total_count == 14
    # categories mapping
    assert "bbands_breakout" in catalog.categories["trend_following"]
    assert "stochastic_cross" in catalog.categories["mean_reversion"]

    one = await service.list_strategies(strategy_name="sma_cross")
    assert one.total_count == 1
    entry = one.available_strategies["sma_cross"]
    assert entry.default_parameters == {"fast_period": 10, "slow_period": 20}
    assert entry.optimization_ranges  # complete parameters carried through

    with pytest.raises(ValueError, match="Unknown strategy"):
        await service.list_strategies(strategy_name="nonexistent")
