"""Shared synthetic OHLCV series for the TA-Lib parity fixtures (plan §1R).

Both the recorder (``record_parity_fixtures.py``) and the parity tests
(``test_talib_parity.py``) draw from this module, so the golden JSON and the
replayed TA-Lib runs see byte-identical input. Deterministic: fixed seed, no I/O.
"""

import numpy as np

SEED = 42
BARS = 120


def synthetic_ohlcv(n: int = BARS, seed: int = SEED) -> dict[str, np.ndarray]:
    """Deterministic OHLCV arrays, oldest-first (same generator as the plan §1R probes)."""
    rng = np.random.default_rng(seed)
    close = 100.0 + np.cumsum(rng.normal(0.0, 1.5, n))
    high = close + rng.uniform(0.2, 2.0, n)
    low = close - rng.uniform(0.2, 2.0, n)
    open_ = (high + low) / 2.0 + rng.normal(0.0, 0.3, n)
    volume = rng.uniform(1e5, 5e5, n)
    return {"open": open_, "high": high, "low": low, "close": close, "volume": volume}


def flat_close(n: int = BARS, value: float = 100.0) -> np.ndarray:
    """Constant close series — separates the RSI zero-range conventions."""
    return np.full(n, value, dtype=float)
