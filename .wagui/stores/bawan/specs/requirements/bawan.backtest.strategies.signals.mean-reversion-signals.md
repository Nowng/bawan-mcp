---
id: bawan.backtest.strategies.signals.mean-reversion-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Emit mean-reversion deviation entries and exits
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 223
    endLine: 244
    digest: sha256:848bf2b6e31de846f5a66e15071a6a83651ca05c51cf4fd8bcd3d26f21245025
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

WHEN the mean_reversion strategy is dispatched, THE SIGNAL GENERATOR SHALL compute the deviation of close from its moving average (default period 20, guarding division by zero), emit entry signals when deviation falls below the negative entry threshold (default 0.02) and exit signals when it rises above the exit threshold (default 0.01), and return the boolean results as pandas Series aligned to close.