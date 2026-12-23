"""Parity: existing pure-Python/pandas formulas vs TA-Lib equivalents (plan §1R).

Golden fixtures: tests/technical/fixtures/parity_golden.json, recorded from the EXISTING
implementations (bawan/technical/indicators.py + frame_indicators.py) on shared synthetic
data (tests/technical/parity_data.py). Regenerate with:
    .venv/bin/python -m tests.technical.record_parity_fixtures

Unified ddof policy (talib_tools._DDOF_POLICY): population standard deviation (ddof=0),
matching TA-Lib's native BBANDS/STDDEV. The legacy frame_indicators.bollinger uses
pandas' sample stdev (ddof=1); test_frame_bollinger_ddof_conversion verifies the
sqrt(n/(n-1)) relation. Known structural divergences (RSI zero-range, 台股 KD EMA
smoothing vs STOCH SMA smoothing, ADX smoothing) are asserted-as-divergent below.
"""

import json
from pathlib import Path

import numpy as np
import pytest

from .parity_data import flat_close, synthetic_ohlcv

talib = pytest.importorskip("talib")

_FIXTURE = Path(__file__).parent / "fixtures" / "parity_golden.json"


def _fixture() -> dict:
    return json.loads(_FIXTURE.read_text())


def _arr(values) -> np.ndarray:
    return np.array([np.nan if v is None else float(v) for v in values], dtype=float)


def _null_pattern(values) -> np.ndarray:
    return np.array([v is None for v in values])


def _assert_same_shape_and_pattern(golden: list, talib_arr: np.ndarray, name: str):
    assert len(golden) == len(talib_arr), f"{name}: length mismatch"
    assert np.array_equal(_null_pattern(golden), np.isnan(talib_arr)), (
        f"{name}: warmup NaN pattern mismatch"
    )


def _assert_close(
    golden: list, talib_arr: np.ndarray, name: str, atol: float = 1e-9, tail: int | None = None
):
    g = _arr(golden)
    t = np.asarray(talib_arr, dtype=float)
    mask = ~np.isnan(g) & ~np.isnan(t)
    if tail is not None:  # convergence-style parity: compare only the tail window
        mask &= np.arange(len(g)) >= len(g) - tail
    assert mask.any(), f"{name}: no overlapping values"
    diff = np.max(np.abs(g[mask] - t[mask]))
    assert diff <= atol, f"{name}: max abs diff {diff} > {atol}"


# ---------------------------------------------------------------------------
# indicators.py (pure Python) vs TA-Lib — exact parity
# ---------------------------------------------------------------------------


def test_sma_parity():
    fx = _fixture()
    d = synthetic_ohlcv()
    _assert_same_shape_and_pattern(fx["indicators"]["sma20"], talib.SMA(d["close"], 20), "sma20")
    _assert_close(fx["indicators"]["sma20"], talib.SMA(d["close"], 20), "sma20")


def test_ema_parity():
    fx = _fixture()
    d = synthetic_ohlcv()
    _assert_same_shape_and_pattern(fx["indicators"]["ema12"], talib.EMA(d["close"], 12), "ema12")
    _assert_close(fx["indicators"]["ema12"], talib.EMA(d["close"], 12), "ema12")


def test_rsi_parity():
    fx = _fixture()
    d = synthetic_ohlcv()
    _assert_same_shape_and_pattern(fx["indicators"]["rsi14"], talib.RSI(d["close"], 14), "rsi14")
    _assert_close(fx["indicators"]["rsi14"], talib.RSI(d["close"], 14), "rsi14")


def test_bollinger_parity_ddof0():
    # indicators.bollinger is population σ (ddof=0) — directly equal to TA-Lib BBANDS.
    fx = _fixture()
    d = synthetic_ohlcv()
    upper, middle, lower = talib.BBANDS(
        d["close"], timeperiod=20, nbdevup=2.0, nbdevdn=2.0, matype=0
    )
    for key, arr in (("upper", upper), ("mid", middle), ("lower", lower)):
        _assert_same_shape_and_pattern(
            fx["indicators"]["bollinger20"][key], arr, f"bollinger20.{key}"
        )
        _assert_close(fx["indicators"]["bollinger20"][key], arr, f"bollinger20.{key}")


# ---------------------------------------------------------------------------
# frame_indicators.py (pandas) vs TA-Lib — exact parity / documented conversions
# ---------------------------------------------------------------------------


def test_frame_sma_ema_rsi_parity():
    fx = _fixture()
    d = synthetic_ohlcv()
    c = d["close"]
    _assert_close(fx["frame"]["sma20"], talib.SMA(c, 20), "frame.sma20")
    _assert_close(fx["frame"]["ema12"], talib.EMA(c, 12), "frame.ema12")
    _assert_close(fx["frame"]["rsi14"], talib.RSI(c, 14), "frame.rsi14", atol=0.05, tail=20)
    # frame_indicators.rsi runs ewm(adjust=False) from the first bar while TA-Lib seeds
    # avg_gain/avg_loss with the SMA of the first `period` deltas — the seed difference
    # decays slowly (measured: 3.1e-2 over the last 20 bars on the fixture data), hence
    # the loose tail tolerance. The pure-Python indicators.rsi (SMA-seeded) IS exact.


def test_frame_bollinger_ddof_conversion():
    # frame bollinger is ddof=1 (sample σ); TA-Lib BBANDS is ddof=0 (population σ).
    # Under the unified policy they relate by sigma_sample = sigma_pop * sqrt(n/(n-1)).
    fx = _fixture()
    d = synthetic_ohlcv()
    n = 20
    upper, middle, lower = talib.BBANDS(
        d["close"], timeperiod=n, nbdevup=2.0, nbdevdn=2.0, matype=0
    )
    factor = np.sqrt(n / (n - 1.0))
    sigma_pop = (upper - lower) / 4.0  # (upper - lower) = 2 * (2σ_pop) → /4 = σ_pop
    upper_s = middle + 2.0 * sigma_pop * factor
    lower_s = middle - 2.0 * sigma_pop * factor
    _assert_close(
        fx["frame"]["bollinger20"]["upper"], upper_s, "frame.bollinger20.upper (ddof-converted)"
    )
    _assert_close(
        fx["frame"]["bollinger20"]["lower"], lower_s, "frame.bollinger20.lower (ddof-converted)"
    )
    _assert_close(fx["frame"]["bollinger20"]["mid"], middle, "frame.bollinger20.mid")
    # Sanity: raw TA-Lib bands must NOT equal the ddof=1 frame bands (the whole point).
    g = _arr(fx["frame"]["bollinger20"]["upper"])
    m = ~np.isnan(g) & ~np.isnan(upper)
    raw_diff = np.max(np.abs(g[m] - upper[m]))
    assert raw_diff > 1e-6, "expected ddof=0 vs ddof=1 divergence on this data"


def test_frame_stochastic_parity():
    # frame_indicators.stochastic(9,3,3) (SMA-smoothed %K/%D) == TA-Lib STOCH(9,3,3)
    # slowk/slowd. Warmup starts differ (frame k defined earlier); compare on overlap.
    fx = _fixture()
    d = synthetic_ohlcv()
    slowk, slowd = talib.STOCH(
        d["high"], d["low"], d["close"], fastk_period=9, slowk_period=3, slowd_period=3
    )
    _assert_close(fx["frame"]["stochastic9"]["k"], slowk, "frame.stochastic9.k", tail=100)
    _assert_close(fx["frame"]["stochastic9"]["d"], slowd, "frame.stochastic9.d", tail=100)


def test_macd_parity_tail_convergence():
    # indicators.macd seeds EMAs with the SMA of the first n values; TA-Lib seeds its
    # own way. The difference decays exponentially — parity holds on the tail window.
    fx = _fixture()
    d = synthetic_ohlcv()
    dif, sig, _osc = talib.MACD(d["close"], fastperiod=12, slowperiod=26, signalperiod=9)
    _assert_close(fx["indicators"]["macd12_26_9"]["dif"], dif, "macd.dif", atol=1e-3, tail=30)
    _assert_close(fx["indicators"]["macd12_26_9"]["signal"], sig, "macd.signal", atol=1e-3, tail=30)


def test_frame_macd_parity_tail_convergence():
    fx = _fixture()
    d = synthetic_ohlcv()
    macd_talib = talib.MACD(d["close"], fastperiod=12, slowperiod=26, signalperiod=9)
    _assert_close(fx["frame"]["macd"]["macd"], macd_talib[0], "frame.macd.macd", atol=1e-3, tail=30)
    _assert_close(
        fx["frame"]["macd"]["signal"], macd_talib[1], "frame.macd.signal", atol=1e-3, tail=30
    )


def test_frame_atr_parity_tail_convergence():
    # frame_indicators.atr seeds Wilder with the SMA of the first `period` true ranges
    # (first TR = high-low); TA-Lib's seeding differs slightly — parity on the tail.
    fx = _fixture()
    d = synthetic_ohlcv()
    atr = talib.ATR(d["high"], d["low"], d["close"], timeperiod=14)
    _assert_close(fx["frame"]["atr14"], atr, "frame.atr14", atol=1e-3, tail=20)


# ---------------------------------------------------------------------------
# Documented divergences (asserted-as-divergent, so regressions are intentional)
# ---------------------------------------------------------------------------


def test_rsi_flat_divergence_documented():
    # Zero total range: indicators.rsi returns 100.0 (loss==0 branch), TA-Lib returns
    # 50.0. Fixture meta documents this; the tool layer never sees flat markets in
    # practice, but the divergence must stay intentional.
    from bawan.technical import indicators

    flat = flat_close()
    assert indicators.rsi(flat.tolist(), 14)[-1] == 100.0
    assert talib.RSI(flat, 14)[-1] == 50.0


def test_kd_vs_stoch_divergence_documented():
    # 台股 KD uses EMA smoothing seeded at 50; TA-Lib STOCH uses SMA smoothing.
    # Algebraically different — parity fixtures use STOCH(9,3,3) vs frame stochastic,
    # NOT indicators.kd.
    from bawan.technical import indicators

    d = synthetic_ohlcv()
    k_raw, _ = indicators.kd(d["high"].tolist(), d["low"].tolist(), d["close"].tolist(), 9, 3, 3)
    slowk, _ = talib.STOCH(
        d["high"], d["low"], d["close"], fastk_period=9, slowk_period=3, slowd_period=3
    )
    g = _arr(k_raw)
    mask = ~np.isnan(g) & ~np.isnan(slowk)
    assert np.max(np.abs(g[mask] - slowk[mask])) > 1.0, "kd vs STOCH expected to diverge materially"
    # The fixture's frame stochastic (SMA-smoothed) is the parity partner, not kd:
    assert _fixture()["meta"]["known_structural_divergences"]["kd_vs_stoch"]


def test_adx_divergence_documented():
    # frame_indicators.adx smooths DX with ewm(alpha=1/n); TA-Lib ADX uses Wilder
    # smoothing of DX. Both live in [0, 100] but are not equal.
    fx = _fixture()
    d = synthetic_ohlcv()
    adx_talib = talib.ADX(d["high"], d["low"], d["close"], timeperiod=14)
    g = _arr(fx["frame"]["adx14"])
    mask = ~np.isnan(g) & ~np.isnan(adx_talib)
    assert mask.any()
    assert np.max(np.abs(g[mask] - adx_talib[mask])) > 1e-3, (
        "adx expected to diverge (smoothing choice)"
    )
    assert np.all((g[mask] >= 0) & (g[mask] <= 100))
