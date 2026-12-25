---
id: bawan.backtest.types.ensemble-member-result
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define ensemble member result payload
sources:
  - path: bawan-mcp/bawan/backtest/types.py
    startLine: 465
    endLine: 475
    digest: sha256:70e37f568658bee9f2c5a4824f8abd0cdd6ff6ca8afe85d6a915d35c88e1778c
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
---

Pydantic payload for each symbol nested in create_strategy_ensemble's individual_results; the same run_vectorbt_backtest shape as MLBacktestResult but carrying ensemble_metrics instead of ml_metrics.