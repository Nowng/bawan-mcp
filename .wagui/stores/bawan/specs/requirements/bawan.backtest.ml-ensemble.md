---
id: bawan.backtest.ml-ensemble
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: ML Ensemble
sources:
  - path: bawan-mcp/bawan/backtest/strategies/ml/ensemble.py
    startLine: 74
    endLine: 106
    digest: sha256:15d1c3e969cb7705977df404b51e66d698eea9e4309ba208dc11f3787541073b
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/ensemble.py
    startLine: 108
    endLine: 135
    digest: sha256:a3dc5edfcc93c7e53444186761f7134aff728d80cdcb3fd4eaefcbc67fa0eab2
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/ensemble.py
    startLine: 167
    endLine: 234
    digest: sha256:1c8271835a11931d638f4a1c0ab95d7259dd1643782a534d99573316195c75ce
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/ensemble.py
    startLine: 247
    endLine: 318
    digest: sha256:8670e6c0b4374bc9f8c42b5bd390a2893c4b77f14db046e2f0d1e0bd46eb0129
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/ensemble.py
    startLine: 331
    endLine: 367
    digest: sha256:d4b60aeba768ae78f0d22e616248a28b28cf3294d1909d8c205aadc5bafa961b
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/ensemble.py
    startLine: 137
    endLine: 165
    digest: sha256:d0de8b921a1460db4a7b0ccdba2bf1632be57a5a00eb0f8f37fdfdd93b8c168c
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/ensemble.py
    startLine: 369
    endLine: 389
    digest: sha256:833e97d63062fda8ea312200bd9e8b31175c790c648daef803a3a17cc883c39f
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
---

WHEN performance weights are requested, THE ENSEMBLE SHALL fall back to equal weights unless every strategy has at least lookback_period returns, then compute annualized Sharpes floored at zero and convert them to weights via exponential weighting that emphasizes better performers, falling back to equal weights when all Sharpes are zero; WHEN volatility weights are requested, THE ENSEMBLE SHALL fall back to equal weights unless every strategy has at least lookback_period returns, then annualize each strategy's volatility (floored at 0.01) and assign inverse-volatility weights normalized to sum to one; WHEN individual signals are collected, THE ENSEMBLE SHALL require each member's output to be boolean Series matching the data length, coercing non-bool dtypes to bool, and IF a member fails validation or raises, THEN IT SHALL substitute all-False fallback signals and log the failed strategy without aborting the ensemble; WHEN ensemble signals are generated, THE ENSEMBLE SHALL start each run from equal weights and empty history, return all-False signals for empty data, collect validated member signals, compute shift-lagged position returns, walk rebalance windows updating weights only from finite returns strictly before the boundary, combine via weighted voting over the per-bar weight history, and retain recent run-local returns for the performance summary; IF generation fails, THEN IT SHALL log the error and RETURN all-False signals; WHEN strategy performance is requested, THE ENSEMBLE SHALL report each member's total return, annualized return, volatility, Sharpe ratio, maximum drawdown, win rate, and current weight computed from its stored run-local returns, falling back to all-zero metrics for strategies without recorded returns; WHEN rebalance_frequency bars have elapsed since the last rebalance, THE ENSEMBLE SHALL recompute weights by the configured method (performance, volatility, or equal; unknown methods only log a warning) and record the rebalance point; IF weight updating raises, THEN IT SHALL log the error without propagating it; WHEN ensemble parameters are validated, THE ENSEMBLE SHALL return True only when it has at least one member strategy, the weighting method is performance, equal, or volatility, lookback and rebalance frequencies are positive, and every member strategy validates; otherwise it returns False.

Derives from maverick.backtesting.strategies.ml.ensemble.calculate-performance-weights, maverick.backtesting.strategies.ml.ensemble.calculate-volatility-weights, maverick.backtesting.strategies.ml.ensemble.generate-individual-signals, maverick.backtesting.strategies.ml.ensemble.generate-signals, maverick.backtesting.strategies.ml.ensemble.get-strategy-performance, maverick.backtesting.strategies.ml.ensemble.update-weights, maverick.backtesting.strategies.ml.ensemble.validate-parameters