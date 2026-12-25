---
id: bawan.backtest.engine.optimize-parameters
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Grid-search strategy parameters
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 454
    endLine: 574
    digest: sha256:1c4122483de5fdce10d07cb3c99cb81e510a5bf7612f0098491af598ecbc6459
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

WHEN a caller supplies a price frame, a signal function, and a parameter grid, THE BACKTEST ENGINE SHALL evaluate every parameter combination in chunks sized by settings, skip combinations whose simulation fails, rank the surviving rows by the optimization metric, and RETURN an OptimizationResult with the best parameters and top-N rows.