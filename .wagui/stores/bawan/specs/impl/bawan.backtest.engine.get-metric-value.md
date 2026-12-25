---
id: bawan.backtest.engine.get-metric-value
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Look up one metric value safely
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 445
    endLine: 451
    digest: sha256:e587f708f30730f249e1a4cfbe4023e5aeb6b00498fe4a241a6b51643aed8cc7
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

Returns the portfolio's value for the named metric via the metric-function table (profit_factor handled specially), raising ValueError for unknown metric names.