"""Valuation-history pure functions (P2 Task 1, node ``bawan.market_data.river-chart-tool``).

River-band computation over historical PER points plus the position/verdict
classification of the current PER. No client, no I/O — the tool shell in
``bawan/market_data/market/valuation_river.py`` feeds it sampled (date, PER)
points and classifies the latest observation.

Conventions (plan §Global Constraints):
* Bands are numpy ``percentile`` (default linear interpolation) at
  5/25/50/75/95 over the *valid* samples.
* A valid sample is a positive float PER; ``None``, zero and negative PER
  (loss-making days) are dropped before computing.
* Fewer than 20 valid samples raises ``ValueError("samples too few")`` —
  the shell converts it to the standard error dict.
* ``position_of`` bucket semantics: a PER exactly on a band edge falls into
  the *upper* bucket (``per == p5`` → ``p5_p25``). Verdict: ``per < p25``
  偏低, ``p25 <= per <= p75`` 合理, ``per > p75`` 偏高.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np

_MIN_SAMPLES = 20
_PERCENTILES = (5, 25, 50, 75, 95)


def compute_river_bands(points: Sequence[tuple[str, float | None]]) -> dict[str, Any]:
    """Compute PER river bands (5/25/50/75/95) over historical points.

    ``points`` is a list of ``(date_str, per)`` pairs in chronological order.
    Invalid PER values (``None``, ``<= 0``) are dropped. Returns
    ``{"bands": [{"percentile": int, "value": float}, ...], "sample_count": int}``
    with bands sorted ascending. Raises ``ValueError`` when fewer than 20 valid
    samples remain.
    """
    values = [float(per) for _, per in points if per is not None and float(per) > 0]
    if len(values) < _MIN_SAMPLES:
        raise ValueError(
            f"samples too few: {len(values)} valid PER points "
            f"(need at least {_MIN_SAMPLES})"
        )
    quantiles = np.percentile(np.asarray(values, dtype=float), _PERCENTILES)
    bands = [
        {"percentile": p, "value": round(float(q), 4)}
        for p, q in zip(_PERCENTILES, quantiles, strict=True)
    ]
    return {"bands": bands, "sample_count": len(values)}


def position_of(
    current_per: float | None, bands_result: dict[str, Any]
) -> tuple[str | None, str | None]:
    """Classify the current PER against precomputed bands.

    Returns ``(position, verdict)`` where ``position`` is one of the six
    buckets ``below_p5 / p5_p25 / p25_p50 / p50_p75 / p75_p95 / above_p95``
    and ``verdict`` is ``偏低 / 合理 / 偏高``. A missing or non-positive
    current PER yields ``(None, None)`` — the shell adds a data note.
    """
    if current_per is None or float(current_per) <= 0:
        return None, None
    per = float(current_per)
    cuts = {b["percentile"]: b["value"] for b in bands_result["bands"]}
    if per < cuts[5]:
        position = "below_p5"
    elif per < cuts[25]:
        position = "p5_p25"
    elif per < cuts[50]:
        position = "p25_p50"
    elif per < cuts[75]:
        position = "p50_p75"
    elif per < cuts[95]:
        position = "p75_p95"
    else:
        position = "above_p95"
    if per < cuts[25]:
        verdict = "偏低"
    elif per <= cuts[75]:
        verdict = "合理"
    else:
        verdict = "偏高"
    return position, verdict


def sample_every_n(dates: Sequence[Any], n: int) -> list[Any]:
    """Keep every *n*-th entry of a chronological date sequence (every 5th day).

    A sequence shorter than the stride is kept intact (never drops everything).
    """
    if n < 1:
        raise ValueError("n must be >= 1")
    if len(dates) <= n:
        return list(dates)
    return list(dates)[::n]
