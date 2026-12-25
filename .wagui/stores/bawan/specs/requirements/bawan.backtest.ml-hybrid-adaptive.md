---
id: bawan.backtest.ml-hybrid-adaptive
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Combine adaptive and online-learning signals
sources:
  - path: bawan-mcp/bawan/backtest/strategies/ml/hybrid_adaptive.py
    startLine: 49
    endLine: 79
    digest: sha256:b7a42ec0aff59eab239aac4a4ae04aafab5299922e39fd8cd3939c7439a81b6f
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

WHEN price data is supplied, THE HYBRID ADAPTIVE STRATEGY SHALL generate entry and exit signals from both the adaptive base strategy and its online-learning component, combine them with weights (base_weight = 1 - online_learning_weight, online weight applied to the online component), threshold the weighted sum at 0.5, and RETURN the combined boolean entry/exit signal Series.

Derives from maverick.backtesting.strategies.ml.hybrid-adaptive.generate-signals