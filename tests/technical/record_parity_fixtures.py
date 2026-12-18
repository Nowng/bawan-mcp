"""Regenerate tests/technical/fixtures/parity_golden.json — the parity golden fixtures.

Plan §1R (2026-12-18-bawan-phase1-indicators-universe-plan.md): golden fixtures comparing
the EXISTING pure-Python / pandas formulas (bawan/technical/indicators.py +
frame_indicators.py) against TA-Lib equivalents on shared synthetic data. This recorder
stores the existing-formula outputs; ``test_talib_parity.py`` replays TA-Lib against them
under the unified ddof policy (population std, ddof=0 — see talib_tools._DDOF_POLICY).

Run:  .venv/bin/python -m tests.technical.record_parity_fixtures
"""

import json
from pathlib import Path
from typing import Any

import pandas as pd

from bawan.technical import frame_indicators, indicators, talib_tools

from .parity_data import BARS, SEED, synthetic_ohlcv

_FIXTURE = Path(__file__).parent / "fixtures" / "parity_golden.json"


def _series_to_list(s: Any) -> list:
    return [None if pd.isna(v) else float(v) for v in s]


def _df_to_lists(df: pd.DataFrame) -> dict[str, list]:
    return {col: _series_to_list(df[col]) for col in df.columns}


def build() -> dict[str, Any]:
    d = synthetic_ohlcv()
    c = d["close"]
    closes = c.tolist()
    highs, lows = d["high"], d["low"]
    hs, ls, cs = (pd.Series(d[k]) for k in ("high", "low", "close"))

    k_raw, d_raw = indicators.kd(highs.tolist(), lows.tolist(), closes, 9, 3, 3)
    dif, sig, osc = indicators.macd(closes)
    upper, mid, lower = indicators.bollinger(closes)

    return {
        "meta": {
            "generator": "tests/technical/record_parity_fixtures.py",
            "data": {
                "bars": BARS,
                "seed": SEED,
                "source": "tests.technical.parity_data.synthetic_ohlcv",
            },
            "params": {
                "sma": 20,
                "ema": 12,
                "rsi": 14,
                "kd": [9, 3, 3],
                "macd": [12, 26, 9],
                "bollinger": [20, 2.0],
                "atr": 14,
                "stochastic": [9, 3, 3],
                "adx": 14,
            },
            "ddof_policy": talib_tools._DDOF_POLICY,
            "known_structural_divergences": {
                "rsi_flat": "indicators.rsi returns 100.0 on zero total range; TA-Lib RSI returns 50.0 "
                "(frame_indicators.rsi also 50.0). See test_rsi_flat_divergence_documented.",
                "kd_vs_stoch": "indicators.kd uses EMA smoothing seeded at 50 (台股 KD 慣例); TA-Lib STOCH "
                "uses SMA smoothing. Not algebraically equal — see test_kd_vs_stoch_divergence_documented.",
                "adx_vs_talib": "frame_indicators.adx smooths DX with ewm(alpha=1/n); TA-Lib ADX uses "
                "Wilder smoothing. Not equal — see test_adx_divergence_documented.",
                "seeding_convergence": "EMA/Wilder seed differences (SMA-seed vs TA-Lib internals, ewm-from-first-bar "
                "vs TA-Lib SMA-seed for frame rsi) converge but slowly; parity asserted on the tail "
                "windows only (macd/atr: atol 1e-3; frame rsi: atol 0.05 over last 20 bars).",
            },
        },
        "indicators": {
            "sma20": _series_to_list(indicators.sma(closes, 20)),
            "ema12": _series_to_list(indicators.ema(closes, 12)),
            "rsi14": _series_to_list(indicators.rsi(closes, 14)),
            "kd9": {"k": _series_to_list(k_raw), "d": _series_to_list(d_raw)},
            "macd12_26_9": {
                "dif": _series_to_list(dif),
                "signal": _series_to_list(sig),
                "osc": _series_to_list(osc),
            },
            "bollinger20": {
                "upper": _series_to_list(upper),
                "mid": _series_to_list(mid),
                "lower": _series_to_list(lower),
            },
        },
        "frame": {
            "sma20": _series_to_list(frame_indicators.sma(cs, 20)),
            "ema12": _series_to_list(frame_indicators.ema(cs, 12)),
            "rsi14": _series_to_list(frame_indicators.rsi(cs, 14)),
            "macd": _df_to_lists(frame_indicators.macd(cs, 12, 26, 9)),
            "atr14": _series_to_list(frame_indicators.atr(hs, ls, cs, 14)),
            "bollinger20": _df_to_lists(frame_indicators.bollinger(cs, 20, 2.0)),
            "stochastic9": _df_to_lists(frame_indicators.stochastic(hs, ls, cs, 9, 3, 3)),
            "adx14": _series_to_list(frame_indicators.adx(hs, ls, cs, 14)),
        },
    }


def main() -> None:
    payload = build()
    _FIXTURE.parent.mkdir(parents=True, exist_ok=True)
    _FIXTURE.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"wrote {_FIXTURE} ({_FIXTURE.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
