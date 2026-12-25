---
id: bawan.backtest-service.impl-4
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Implement the compare_strategies body
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 284
    endLine: 320
    digest: sha256:1a2666bfd77fa8bdac91525b1d5b9af66143149e22c837a774dc4def542b9dbc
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

Implements compare_strategies: defaults the strategy list, gathers per-strategy backtests with bounded concurrency, raises when nothing succeeds, appends StrategyComparisonFailure entries, and extends the summary with the failure count.