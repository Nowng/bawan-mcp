---
id: bawan.backtest.ml-ensemble-voting
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Combine member signals by weighted voting
sources:
  - path: bawan-mcp/bawan/backtest/strategies/ml/ensemble_voting.py
    startLine: 20
    endLine: 132
    digest: sha256:aabb600cfa0d053e785a8da994e5ef7d98e98097ec876e6da5003fbd30276744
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

WHEN ensemble signals are combined, THE ENSEMBLE VOTING SHALL accumulate weight-qualified member entry/exit votes into normalized agreement fractions and emit a signal where agreement exceeds the method's threshold (weighted uses the configured entry/exit thresholds defaulting to 0.5; majority 0.5; supermajority 0.67; consensus 0.8), resolving simultaneous entry/exit conflicts by keeping the stronger vote and suppressing signals weaker than min_signal_strength, while returning all-False signals when no strategy carries a positive weight.

Derives from maverick.backtesting.strategies.ml.ensemble-voting.combine-weighted-signals