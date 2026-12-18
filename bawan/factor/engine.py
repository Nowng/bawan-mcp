"""§3A 因子引擎（純計算、無 IO）。

逆向來源：stock/alphalens-reloaded/alphalens_reloaded/（performance.py、
utils.py）——information coefficient、quantile returns、factor decay、
rank autocorrelation 的数学骨架；本專案以 pandas/numpy 重寫，
不引入 alphalens 執行期依賴。

契約（tests/factor/test_engine.py 手算 golden 錨定）：
- forward_returns(close, horizon) = close.shift(-h)/close − 1。
- information_coefficient：逐日截面 Spearman；pairwise NaN 跳過、
  有效觀察 <2 或 rank 變異為 0 的日期不計入；coverage = 有效日/總日。
- quantile_returns：逐日 rank-based 分桶（ties 安全、小 n robust）；
  bucket = floor(pos × nq / n)，pos 為因子值升序秩（0-based）。
- ic_std == 0 → icir / t_stat 為 None（避免除零）。
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd

__all__ = [
    "factor_decay",
    "forward_returns",
    "information_coefficient",
    "quantile_returns",
    "rank_autocorrelation",
]


def _validate_horizon(horizon: int) -> None:
    if not isinstance(horizon, int) or isinstance(horizon, bool) or horizon < 1:
        raise ValueError(f"horizon must be a positive int, got {horizon!r}")


def _check_pair(factor: pd.DataFrame, fwd: pd.DataFrame) -> None:
    if factor.empty or fwd.empty:
        raise ValueError("factor panel is empty")
    if (
        factor.shape != fwd.shape
        or not factor.index.equals(fwd.index)
        or not list(factor.columns) == list(fwd.columns)
    ):
        raise ValueError("factor and forward returns must have the same shape")


def forward_returns(close: pd.DataFrame, horizon: int) -> pd.DataFrame:
    """前視報酬：close.shift(-h)/close − 1；最後 h 日為 NaN。"""
    _validate_horizon(horizon)
    return close.shift(-horizon) / close - 1.0


def _spearman(x: np.ndarray, y: np.ndarray) -> float | None:
    """單日截面 Spearman：rank 後 Pearson；任一侧變異為 0 → None。"""
    if len(x) < 2:
        return None
    rx = pd.Series(x).rank().to_numpy()
    ry = pd.Series(y).rank().to_numpy()
    if np.std(rx) == 0 or np.std(ry) == 0:
        return None
    return float(np.corrcoef(rx, ry)[0, 1])


def _daily_ic(factor: pd.DataFrame, fwd: pd.DataFrame) -> tuple[list[dict[str, Any]], float]:
    """逐日截面 Spearman；回傳 (series, coverage)。"""
    valid_factor = factor.notna()
    valid_fwd = fwd.notna()
    valid = valid_factor & valid_fwd
    series: list[dict[str, Any]] = []
    for date in factor.index:
        mask = valid.loc[date].to_numpy()
        n_valid = int(mask.sum())
        if n_valid < 2:
            continue
        ic = _spearman(factor.loc[date].to_numpy()[mask], fwd.loc[date].to_numpy()[mask])
        if ic is None:
            continue
        series.append({"date": date.isoformat(), "ic": ic})
    coverage = len(series) / len(factor.index) if len(factor.index) else 0.0
    return series, coverage


def information_coefficient(factor: pd.DataFrame, fwd: pd.DataFrame) -> dict[str, Any]:
    """IC 統計：逐日 Spearman 序列＋mean/std(ddof=1)/icir/t-stat/coverage。

    ic_std == 0（或無有效日）時 icir 與 t_stat 為 None。
    """
    _check_pair(factor, fwd)
    series, coverage = _daily_ic(factor, fwd)
    if not series:
        return {
            "series": [],
            "ic_mean": None,
            "ic_std": None,
            "icir": None,
            "t_stat": None,
            "coverage": coverage,
        }
    ics = np.array([point["ic"] for point in series], dtype=float)
    ic_mean = float(ics.mean())
    ic_std = float(ics.std(ddof=1)) if len(ics) > 1 else 0.0
    if ic_std == 0 or math.isnan(ic_std):
        icir: float | None = None
        t_stat: float | None = None
    else:
        icir = ic_mean / ic_std
        t_stat = ic_mean / (ic_std / math.sqrt(len(ics)))
    return {
        "series": series,
        "ic_mean": ic_mean,
        "ic_std": ic_std,
        "icir": icir,
        "t_stat": t_stat,
        "coverage": coverage,
    }


def quantile_returns(
    factor: pd.DataFrame, fwd: pd.DataFrame, n_quantiles: int = 5
) -> dict[str, Any]:
    """逐日 rank-based 分桶前視報酬；spread = 最高桶 − 最低桶均值差。

    bucket(pos) = floor(pos × nq / n)，pos 為因子值升序秩（0-based）；
    有效觀察 < n_quantiles 的日期跳過。
    """
    if not isinstance(n_quantiles, int) or isinstance(n_quantiles, bool) or n_quantiles < 2:
        raise ValueError(f"n_quantiles must be an int >= 2, got {n_quantiles!r}")
    _check_pair(factor, fwd)
    valid = factor.notna() & fwd.notna()
    bucket_returns: dict[int, list[float]] = {q: [] for q in range(n_quantiles)}
    days = 0
    for date in factor.index:
        mask = valid.loc[date].to_numpy()
        n_valid = int(mask.sum())
        if n_valid < n_quantiles:
            continue
        values = factor.loc[date].to_numpy()[mask]
        returns = fwd.loc[date].to_numpy()[mask]
        order = np.argsort(values, kind="stable")
        for pos, idx in enumerate(order):
            bucket = (pos * n_quantiles) // n_valid
            bucket_returns[bucket].append(float(returns[idx]))
        days += 1
    rows = [
        {
            "quantile": q + 1,  # 1 = 最低因子值
            "mean_return": float(np.mean(bucket_returns[q])) if bucket_returns[q] else None,
        }
        for q in range(n_quantiles)
    ]
    bottom = rows[0]["mean_return"]
    top = rows[-1]["mean_return"]
    spread = top - bottom if bottom is not None and top is not None else None
    return {"quantile_returns": rows, "spread": spread, "days": days}


def factor_decay(
    factor: pd.DataFrame, close: pd.DataFrame, horizons: list[int]
) -> list[dict[str, Any]]:
    """因子衰減：各 horizon 的 ic_mean/icir（內部重用 information_coefficient）。"""
    if factor.empty:
        raise ValueError("factor panel is empty")
    result: list[dict[str, Any]] = []
    for horizon in horizons:
        _validate_horizon(horizon)
        fwd = forward_returns(close, horizon)
        ic = information_coefficient(factor, fwd)
        result.append({"horizon": horizon, "ic_mean": ic["ic_mean"], "icir": ic["icir"]})
    return result


def rank_autocorrelation(factor: pd.DataFrame, periods: int = 1) -> float | None:
    """rank 自相關：截面 rank 後，t 期與 t−periods 期 rank 的 Pearson 均值。

    無可比較期（列數 < periods+1）→ None。turnover = 1 − autocorr 由 service 層算。
    """
    if not isinstance(periods, int) or isinstance(periods, bool) or periods < 1:
        raise ValueError(f"periods must be a positive int, got {periods!r}")
    if factor.empty:
        raise ValueError("factor panel is empty")
    if len(factor.index) < periods + 1:
        return None
    ranks = factor.rank(axis=1)
    values = ranks.to_numpy(dtype=float)
    cors: list[float] = []
    for i in range(periods, len(factor.index)):
        prev = values[i - periods]
        curr = values[i]
        mask = ~np.isnan(prev) & ~np.isnan(curr)
        if mask.sum() < 2:
            continue
        if np.std(prev[mask]) == 0 or np.std(curr[mask]) == 0:
            continue
        cors.append(float(np.corrcoef(prev[mask], curr[mask])[0, 1]))
    if not cors:
        return None
    return float(np.mean(cors))
