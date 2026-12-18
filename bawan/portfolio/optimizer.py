"""§2B portfolio_optimize — PyPortfolioOpt wrapper（純計算、延遲 import）。

逆向自 spec `bawan.taalgo.portfolio-optimizer-reverse`（用戶 2026-12-18 confirm）：
- pypfopt 優化器收**價格**：mean_historical_return/sample_cov 內部 pct_change
  （live probe 驗證，2026-12-18）；HRPOpt 例外，收日報酬。
- diagnostics（expected_return/volatility/sharpe_ratio）用同一份年化 mu/cov 經
  `pypfopt.base_optimizer.portfolio_performance` 計算，跨 objective 直接可比。
- long-only：weight_bounds=(0, 1)；clean_weights 後 renormalize 加總 1。
- efficient_risk 目標低於最小波動 → 不可行，轉譯 ValueError。

頂層只 import pandas/numpy——pypfopt 在函數內延遲 import（talib 先例：extra
缺席時模組仍可收集、register() 由 guard 跳過 portfolio_optimize）。
"""

from __future__ import annotations

import logging
from importlib.util import find_spec

import pandas as pd

logger = logging.getLogger(__name__)

#: 合併後最少列數——sample_cov 在小於此值時退化（服務層檢查用）。
MIN_PRICES_ROWS = 30


def is_available() -> bool:
    """Guard probe for register(): True when the portfolio-opt extra is importable."""
    return find_spec("pypfopt") is not None


def _annualized(prices: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame]:
    """(mu, cov) 年化——pypfopt 優化器的同一輸入（收價格、內部 pct_change）。"""
    from pypfopt import expected_returns, risk_models

    mu = expected_returns.mean_historical_return(prices)
    cov = risk_models.sample_cov(prices)
    return mu, cov


def _ensure_scipy_linkage_methods() -> None:
    """scipy 1.18 移除私有常數 `scipy.cluster.hierarchy._LINKAGE_METHODS`，但
    pypfopt 1.6.0（含 GitHub master 0186e70，上游尚無修正）HRPOpt.optimize()
    仍用它驗證 linkage_method。還原 1.18 前的原值（maverick-mcp venv scipy
    hierarchy.py:143 實測）使 HRP 在兩條 scipy 版本線皆可行；scipy<1.18 為 no-op。

    見 spec `bawan.taalgo.portfolio-optimizer-reverse` review note 與 Phase 2 ledger。
    """
    import scipy.cluster.hierarchy as sch

    if not hasattr(sch, "_LINKAGE_METHODS"):
        sch._LINKAGE_METHODS = {
            "single": 0,
            "complete": 1,
            "average": 2,
            "centroid": 3,
            "median": 4,
            "ward": 5,
            "weighted": 6,
        }


def _renormalize(weights: dict[str, float]) -> dict[str, float]:
    """clean_weights 的 4 位小數舍入可能偏離 1——重新正規化。"""
    total = sum(weights.values())
    if total <= 0:
        raise ValueError("optimizer returned non-positive total weight")
    return {sym: w / total for sym, w in weights.items()}


def _diagnostics(
    weights: dict[str, float],
    mu: pd.Series,
    cov: pd.DataFrame,
    risk_free_rate: float,
) -> dict[str, float]:
    from pypfopt.base_optimizer import portfolio_performance

    ret, vol, sharpe = portfolio_performance(weights, mu, cov, risk_free_rate=risk_free_rate)
    return {
        "expected_return": float(ret),
        "volatility": float(vol),
        "sharpe_ratio": float(sharpe),
    }


def optimize_max_sharpe(
    prices: pd.DataFrame,
    risk_free_rate: float = 0.0,
) -> tuple[dict[str, float], dict[str, float]]:
    """最大 Sharpe（tangency）組合。回傳 (weights, diagnostics)。"""
    from pypfopt import EfficientFrontier

    mu, cov = _annualized(prices)
    ef = EfficientFrontier(mu, cov, weight_bounds=(0, 1))
    raw = ef.max_sharpe(risk_free_rate=risk_free_rate)
    weights = _renormalize({k: float(v) for k, v in raw.items()})
    return weights, _diagnostics(weights, mu, cov, risk_free_rate)


def optimize_min_volatility(
    prices: pd.DataFrame,
) -> tuple[dict[str, float], dict[str, float]]:
    """全局最小波動組合。回傳 (weights, diagnostics)。"""
    from pypfopt import EfficientFrontier

    mu, cov = _annualized(prices)
    ef = EfficientFrontier(mu, cov, weight_bounds=(0, 1))
    raw = ef.min_volatility()
    weights = _renormalize({k: float(v) for k, v in raw.items()})
    return weights, _diagnostics(weights, mu, cov, 0.0)


def optimize_efficient_risk(
    prices: pd.DataFrame,
    target_volatility: float,
    risk_free_rate: float = 0.0,
) -> tuple[dict[str, float], dict[str, float]]:
    """波動上限=target 下極大化期望報酬。target 低於最小波動 → ValueError。"""
    from pypfopt import EfficientFrontier

    mu, cov = _annualized(prices)
    ef = EfficientFrontier(mu, cov, weight_bounds=(0, 1))
    try:
        raw = ef.efficient_risk(target_volatility)
    except Exception as exc:  # cvxpy/solver 不可行 → 契約錯誤（spec note 記錄）
        raise ValueError(f"efficient_risk target {target_volatility} infeasible: {exc}") from exc
    weights = _renormalize({k: float(v) for k, v in raw.items()})
    return weights, _diagnostics(weights, mu, cov, risk_free_rate)


def optimize_hrp(prices: pd.DataFrame) -> tuple[dict[str, float], dict[str, float]]:
    """Hierarchical Risk Parity——HRPOpt 收日報酬（唯一不收價格的 objective）。"""
    from pypfopt import HRPOpt

    _ensure_scipy_linkage_methods()
    mu, cov = _annualized(prices)
    returns = prices.pct_change().dropna()
    hrp = HRPOpt(returns=returns)
    hrp.optimize()
    raw = hrp.clean_weights()
    weights = _renormalize({k: float(v) for k, v in raw.items()})
    return weights, _diagnostics(weights, mu, cov, 0.0)
