---
id: bawan.backtest.ml-adaptive
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: ML Adaptive
sources:
  - path: bawan-mcp/bawan/backtest/strategies/ml/adaptive.py
    startLine: 114
    endLine: 142
    digest: sha256:0e3e3e61449d534a63fbc5b0e2fdfefbc18884ccccb39f082440906e08e0ce66
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/adaptive.py
    startLine: 144
    endLine: 164
    digest: sha256:ad9435d19bfc82040090eca1efc0f366558ae9003237750043473c414f959ad1
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/adaptive.py
    startLine: 183
    endLine: 209
    digest: sha256:caa8cc75d6ea63676c13fa05415696d9a7289076646c93083ed8aa4ab5ff2d8c
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/adaptive.py
    startLine: 95
    endLine: 112
    digest: sha256:1ee5cde343f938c6406dc8f3a986a5d76083bec37880edf9a1900d678c5e6dfc
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/adaptive.py
    startLine: 211
    endLine: 259
    digest: sha256:b7adeafc992135749d4c5bc3863d11498c7560f193daff2d9ddb440977302643
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/adaptive.py
    startLine: 274
    endLine: 279
    digest: sha256:f7d9ef6c55cd8c05b183368c7ff6a2c6558842e2d7c2829c8d1a848b69aec1f7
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

WHEN a performance gradient is supplied, THE ADAPTIVE STRATEGY SHALL move each present adaptable parameter by gradient x learning rate x step size, clamped to the parameter's min/max bounds (defaulting to half/double the current value), and log each change; WHEN random-search adaptation runs, THE ADAPTIVE STRATEGY SHALL perturb each present adaptable parameter by a normal draw of scale |current| x 0.1, drawn from the seeded local rng when one was supplied (otherwise legacy global numpy state), clamped to min/max bounds, and keep the trial value for the next performance cycle to judge; WHEN recent performance is reported, THE ADAPTIVE STRATEGY SHALL adapt parameters by the configured method — gradient from the performance change when history exists, or random search — append the adapted parameters to history, and IF adaptation raises, THEN IT SHALL log the error without propagating it; THE ADAPTIVE STRATEGY SHALL score a return series with the annualized Sharpe ratio (mean/std x sqrt(252)), returning 0.0 for empty series or zero-variance returns so adaptation never divides by zero; WHEN signals are generated, THE ADAPTIVE STRATEGY SHALL produce the base strategy's entry/exit signals, track position returns over the lookback window, adapt parameters every adaptation_frequency steps and regenerate signals with the adapted parameters, and IF signal generation fails, THEN IT SHALL log the error and RETURN all-False signals; WHEN a reset is requested, THE ADAPTIVE STRATEGY SHALL restore the base strategy's parameters to a copy of the stored originals and clear the performance history, parameter history, and adaptation marker.

Derives from maverick.backtesting.strategies.ml.adaptive.adapt-parameters-gradient, maverick.backtesting.strategies.ml.adaptive.adapt-parameters-random-search, maverick.backtesting.strategies.ml.adaptive.adapt-parameters, maverick.backtesting.strategies.ml.adaptive.calculate-performance-metric, maverick.backtesting.strategies.ml.adaptive.generate-signals, maverick.backtesting.strategies.ml.adaptive.reset-to-original