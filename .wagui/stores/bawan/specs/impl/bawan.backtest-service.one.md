---
id: bawan.backtest-service.one
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.7
title: Backtest one strategy within comparison
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 294
    endLine: 303
    digest: sha256:542fa7a13b990e04cb503ca6778b9a5842679e5e19fb3a6562c206aadf4c320c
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

Runs one strategy's backtest inside compare_strategies using default-merged parameters and the service's initial capital.