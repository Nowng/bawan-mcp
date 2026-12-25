---
id: bawan.backtest.strategies.signals.ema-crossover-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Emit EMA crossover entries and exits
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 205
    endLine: 220
    digest: sha256:932cae67c6f00088289deac38c31013e9c7a81ec744b7c4b0568fde60e59a9de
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

WHEN the ema_cross strategy is dispatched, THE SIGNAL GENERATOR SHALL compute fast and slow exponential moving averages over close (defaults 12 and 26) and emit entry signals where the fast EMA crosses above the slow EMA and exit signals where it crosses below.