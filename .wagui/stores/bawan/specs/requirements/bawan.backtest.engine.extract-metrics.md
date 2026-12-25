---
id: bawan.backtest.engine.extract-metrics
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Extract full backtest metrics
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 234
    endLine: 273
    digest: sha256:410859ea5c069c9ef05347d94054aefe7fa412f4cd39a3e3d2d32da01eadfa2a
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

WHEN a simulation completes, THE BACKTEST ENGINE SHALL assemble the full BacktestMetrics from the portfolio — returns, risk-adjusted ratios, drawdown, win rate, profit factor, expectancy, trade statistics, Kelly, recovery, and risk-reward — collapsing any failing metric to its default.