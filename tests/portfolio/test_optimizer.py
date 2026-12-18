"""§2B portfolio_optimize — optimizer.py 純計算測試（合成價格、無 IO、無網路）。

設計錨點（plan §2B、spec bawan.taalgo.portfolio-optimizer-reverse）：
- optimizer.py 頂層只 pandas/numpy；pypfopt 延遲 import（talib 先例）。
- 權重 long-only、加總 1（clean_weights() 後 renormalize）。
- efficient_risk 目標低於最小波動 → ValueError（pypfopt 內部異常轉譯）。
- diagnostics：expected_return / volatility / sharpe_ratio（皆年化、同一 mu/cov 計算）。
- HRPOpt 收日報酬（prices.pct_change().dropna()），非價格。
"""

import numpy as np
import pandas as pd
import pytest

from bawan.portfolio import optimizer


def _prices(n: int = 250) -> pd.DataFrame:
    """三資產不同 drift/vol 的合成價格（正 drift → max_sharpe 前緣可行）。"""
    rng = np.random.default_rng(42)
    idx = pd.bdate_range("2024-01-02", periods=n)
    spec = {"AAAA": (0.0010, 0.010), "BBBB": (0.0020, 0.020), "CCCC": (0.0002, 0.015)}
    data = {
        sym: 100.0 * np.cumprod(1.0 + rng.normal(mu, sigma, n)) for sym, (mu, sigma) in spec.items()
    }
    return pd.DataFrame(data, index=idx)


def test_is_available_is_true_with_pypfopt_installed():
    # 開發環境已裝 portfolio-opt extra；probe 本身不得抛錯。
    assert optimizer.is_available() is True


def test_max_sharpe_weights_long_only_sum_one():
    weights, _ = optimizer.optimize_max_sharpe(_prices())
    assert set(weights) == {"AAAA", "BBBB", "CCCC"}
    assert sum(weights.values()) == pytest.approx(1.0, abs=1e-6)
    assert all(w >= -1e-9 for w in weights.values())


def test_min_volatility_weights_long_only_sum_one():
    weights, _ = optimizer.optimize_min_volatility(_prices())
    assert sum(weights.values()) == pytest.approx(1.0, abs=1e-6)
    assert all(w >= -1e-9 for w in weights.values())


def test_efficient_risk_feasible_target_hits_volatility():
    _, diag_min = optimizer.optimize_min_volatility(_prices())
    target = diag_min["volatility"] * 1.5
    weights, diag = optimizer.optimize_efficient_risk(_prices(), target)
    assert sum(weights.values()) == pytest.approx(1.0, abs=1e-6)
    assert diag["volatility"] == pytest.approx(target, rel=0.05)


def test_efficient_risk_infeasible_target_raises_valueerror():
    _, diag_min = optimizer.optimize_min_volatility(_prices())
    with pytest.raises(ValueError):
        optimizer.optimize_efficient_risk(_prices(), diag_min["volatility"] * 0.5)


def test_hrp_weights_long_only_sum_one():
    weights, _ = optimizer.optimize_hrp(_prices())
    assert sum(weights.values()) == pytest.approx(1.0, abs=1e-6)
    assert all(w >= -1e-9 for w in weights.values())


def test_diagnostics_fields_present_and_finite():
    _, diag = optimizer.optimize_max_sharpe(_prices())
    assert set(diag) == {"expected_return", "volatility", "sharpe_ratio"}
    assert diag["volatility"] > 0
    assert np.isfinite(diag["expected_return"])
    assert np.isfinite(diag["sharpe_ratio"])


def test_max_sharpe_sharpe_not_below_min_volatility():
    _, diag_ms = optimizer.optimize_max_sharpe(_prices())
    _, diag_mv = optimizer.optimize_min_volatility(_prices())
    assert diag_ms["sharpe_ratio"] >= diag_mv["sharpe_ratio"] - 1e-6
