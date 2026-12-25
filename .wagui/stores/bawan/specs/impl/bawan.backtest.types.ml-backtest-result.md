---
id: bawan.backtest.types.ml-backtest-result
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define ML backtest result payload
sources:
  - path: bawan-mcp/bawan/backtest/types.py
    startLine: 401
    endLine: 417
    digest: sha256:6e9900353f07ac0e79ac84c8e628644b32c59f8d3d782238af76880a3932c290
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

Pydantic payload for run_ml_strategy_backtest built from run_vectorbt_backtest output plus ml_metrics; legacy trades rows have no fixed shape and ml_metrics varies by strategy type, so both are modeled as dict[str, Any].