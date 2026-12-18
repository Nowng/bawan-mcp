"""Pure OHLCV resampling helper (§2C of the Phase 2 plan).

No MCP, no network, no bawan imports — a plain pandas transformation over
the frame contract :class:`~bawan.technical.price_adapter.PriceHistoryAdapter`
guarantees (Title Case ``Open/High/Low/Close/Volume`` columns on a
``DatetimeIndex``, one row per trading day).
"""

import pandas as pd

# Frame contract columns (price_adapter.py:84,105-121).
_OHLCV_COLUMNS = ("Open", "High", "Low", "Close", "Volume")

# Whitelisted calendar frequencies: weekly bars and month-end bars. Anything
# else (pandas legacy aliases like "M", intraday freqs, daily) raises instead
# of silently producing bars the downstream rubrics were never designed for.
_ALLOWED_FREQS = ("W", "ME")

_AGG_RULES: dict[str, str] = {
    "Open": "first",
    "High": "max",
    "Low": "min",
    "Close": "last",
    "Volume": "sum",
}


def resample_ohlcv(frame: pd.DataFrame, freq: str) -> pd.DataFrame:
    """Resample a daily OHLCV frame to ``freq`` calendar bars.

    Aggregation per bucket: ``Open``=first, ``High``=max, ``Low``=min,
    ``Close``=last, ``Volume``=sum. Buckets with no trading days (all-NaN
    rows) are dropped, so the result only contains periods with data.

    Raises:
        ValueError: if `frame` is empty, is missing any OHLCV column, or
            `freq` is not in the whitelist (the message lists the allowed
            freqs).
    """
    if frame.empty:
        raise ValueError("Cannot resample an empty price frame")

    missing = [c for c in _OHLCV_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError("Price frame missing required columns: " + ", ".join(missing))

    if freq not in _ALLOWED_FREQS:
        raise ValueError(f"Unsupported freq {freq!r}; allowed: {', '.join(_ALLOWED_FREQS)}")

    out = frame[list(_OHLCV_COLUMNS)].resample(freq).agg(_AGG_RULES)
    # Empty buckets have NaN prices but Volume.sum() collapses to 0.0, so
    # "all NaN" never holds — drop on the price columns instead.
    return out.dropna(subset=["Open", "High", "Low", "Close"], how="all")
