---
id: bawan.backtest.strategies.signals.sma-crossover-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Emit SMA crossover entries and exits
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 114
    endLine: 129
    digest: sha256:966dfa34fa898fc97316f0cc18bfdb2078bb9d4f6ebc31677695d81c78fd2b56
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

WHEN the SMA crossover strategy is dispatched, THE SIGNAL GENERATOR SHALL compute fast and slow simple moving averages over close (defaults 10 and 20, also accepting fast_window/slow_window parameter aliases) and emit entry signals where the fast MA crosses above the slow MA and exit signals where it crosses below.