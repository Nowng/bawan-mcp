---
id: bawan.backtest.types.ml-training-result
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define ML training result payload
sources:
  - path: bawan-mcp/bawan/backtest/types.py
    startLine: 420
    endLine: 430
    digest: sha256:318ff9254d73d5463da6d4664f5ec3eed22c48cb9b3a53555a26d8cce6415729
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

Pydantic payload for train_ml_predictor carrying symbol, model type, training period, data point and target counts, return threshold, model parameters, and training metrics.