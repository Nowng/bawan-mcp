---
id: bawan.backtest.strategies.signals.macd-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Emit MACD signal-line crossover entries and exits
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 149
    endLine: 170
    digest: sha256:a52589235ffb50e7ad1607c8c121d6c1ed23114e2d0de4e7690d0279175385fd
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

WHEN the MACD strategy is dispatched, THE SIGNAL GENERATOR SHALL compute the MACD line and signal line over close with the configured windows (defaults 12, 26, and 9) and emit entry signals where the MACD line crosses above the signal line and exit signals where it crosses below.