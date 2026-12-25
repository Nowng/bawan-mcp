---
id: bawan.backtest.engine.run-backtest
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run single-symbol backtest
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 304
    endLine: 360
    digest: sha256:17ac781074eb9dfc1a21e045a071b419e86cf292390af0209f1e8e7050bd26da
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

WHEN a caller supplies a price frame with entry and exit signal series of matching length, THE BACKTEST ENGINE SHALL run one vectorized portfolio simulation using the configured initial capital, fees, and slippage, and RETURN a BacktestResult carrying metrics, trades, equity curve, drawdown series, and the frame's date range.