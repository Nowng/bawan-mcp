---
id: bawan.backtest.reporting.adapt
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Normalize bawan and rtk result shapes
sources:
  - path: bawan-mcp/bawan/backtest/reporting.py
    startLine: 104
    endLine: 140
    digest: sha256:4489421c404930760bb5329d1e728dd206fe6e8671327c9407be09b4bb7d48c2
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

WHEN a backtest result is supplied, THE REPORT GENERATOR SHALL normalize both the bawan BacktestResult and the rtk structural stub shapes onto the eight-metric rtk stats keys, mapping bawan field names (annual_return → annualized_return, sharpe_ratio → sharpe, sortino_ratio → sortino, total_trades → num_trades) and deriving per-bar returns from the equity curve. IF the rtk stats miss a metric key, THEN THE REPORT GENERATOR SHALL raise ValueError; a None profit_factor is normalized to NaN.