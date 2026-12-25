---
id: bawan.backtest.engine.profit-factor
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Compute profit factor with status
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 214
    endLine: 223
    digest: sha256:678529dffc6fe61f929872b936c8ce82b57497dea4891af23027028abd63e19c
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

WHEN extracting metrics, THE BACKTEST ENGINE SHALL compute the profit factor as the Decimal-exact ratio of summed positive trade PnL to summed negative trade PnL, reporting status 'finite', 'no_trades', 'no_losses', or 'no_realized_pnl'.