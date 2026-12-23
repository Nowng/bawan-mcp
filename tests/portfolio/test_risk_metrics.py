"""Unit tests for pure computation functions in risk.py.

Tests historical VaR and beta-weighted delta calculations.
"""

import numpy as np
import pandas as pd

from bawan.portfolio.risk import (
    compute_beta_weights,
    compute_historical_var,
    compute_portfolio_beta,
)


def test_compute_historical_var_basic():
    """Test VaR calculation with known returns."""
    # Create 3 positions with 100 days of returns
    np.random.seed(42)
    position_returns = {
        "AAPL": pd.Series(np.random.normal(0.001, 0.02, 100)),
        "MSFT": pd.Series(np.random.normal(0.0005, 0.015, 100)),
    }
    weights = {"AAPL": 0.6, "MSFT": 0.4}

    result = compute_historical_var(position_returns, weights, confidence=0.95)

    # VaR should be positive (loss), and reasonable magnitude
    assert result > 0
    assert isinstance(result, float)
    # With these params, expect VaR around 2-5% of portfolio value
    assert result < 0.1  # less than 10% loss


def test_compute_historical_var_empty_portfolio():
    """Empty portfolio should return 0."""
    result = compute_historical_var({}, {}, confidence=0.95)
    assert result == 0.0


def test_compute_beta_weights_basic():
    """Test beta calculation with known covariance."""
    np.random.seed(42)
    # Create market returns (SPY)
    market_returns = pd.Series(np.random.normal(0.0005, 0.01, 100))

    # Create position returns with known beta relationships
    position_returns = {
        "AAPL": market_returns * 1.5 + pd.Series(np.random.normal(0, 0.005, 100)),
        "MSFT": market_returns * 0.8 + pd.Series(np.random.normal(0, 0.005, 100)),
    }

    result = compute_beta_weights(position_returns, market_returns)

    assert "AAPL" in result
    assert "MSFT" in result
    # AAPL should have beta ~1.5, MSFT ~0.8
    assert 1.0 < result["AAPL"] < 2.0
    assert 0.5 < result["MSFT"] < 1.2


def test_compute_beta_weights_insufficient_data():
    """Insufficient data should return None for that symbol."""
    market_returns = pd.Series([0.01] * 5)  # too short
    position_returns = {"AAPL": pd.Series([0.02] * 5)}

    result = compute_beta_weights(position_returns, market_returns)
    assert result["AAPL"] is None


def test_compute_portfolio_beta_weighted_average():
    """Test portfolio beta is weighted average of position betas."""
    betas = {"AAPL": 1.5, "MSFT": 0.8}
    weights = {"AAPL": 0.6, "MSFT": 0.4}

    result = compute_portfolio_beta(betas, weights)

    # Expected: 0.6 * 1.5 + 0.4 * 0.8 = 0.9 + 0.32 = 1.22
    assert abs(result - 1.22) < 0.01


def test_compute_portfolio_beta_with_none_betas():
    """None betas should be excluded from average."""
    betas = {"AAPL": 1.5, "MSFT": None, "GOOGL": 1.0}
    weights = {"AAPL": 0.5, "MSFT": 0.3, "GOOGL": 0.2}

    result = compute_portfolio_beta(betas, weights)
    # Should only average AAPL (1.5) and GOOGL (1.0)
    # Weighted: (0.5*1.5 + 0.2*1.0) / (0.5+0.2) = 0.95 / 0.7 ≈ 1.357
    assert abs(result - 1.357) < 0.01
