---
id: bawan.backtest.engine.run-combined-backtest
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run combined multi-symbol backtest
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 363
    endLine: 442
    digest: sha256:507e84d401960edbf611e93bba411072a5634809cbd9e848bf1c764525e66363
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

WHEN a caller supplies aligned 2D close/entries/exits frames and a per-trade size in (0, 1], THE BACKTEST ENGINE SHALL validate their shape and the size, run one joint portfolio simulation with shared cash and percent-of-equity sizing, and RETURN a CombinedBacktestResult whose statistics derive from the single combined equity curve.