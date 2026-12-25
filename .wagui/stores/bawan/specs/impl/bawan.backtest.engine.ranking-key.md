---
id: bawan.backtest.engine.ranking-key
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Rank optimization result rows
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 548
    endLine: 555
    digest: sha256:67024dda9b253e2319f66a800b3434851caf9677334602451a4ffe030b003b25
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

Returns the sort key for optimization rows: profit-factor rows are ordered by status tier (no_losses above finite, finite above the rest) before the metric value; all other metrics rank by the metric value alone.