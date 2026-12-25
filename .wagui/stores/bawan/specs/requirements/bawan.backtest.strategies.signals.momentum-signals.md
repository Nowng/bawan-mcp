---
id: bawan.backtest.strategies.signals.momentum-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Emit momentum threshold entries and exits
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 190
    endLine: 202
    digest: sha256:7aad529c7c3ab80da5d59fe5a488f34816de5e9e309289d3344d4b11e01c5466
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

WHEN the momentum strategy is dispatched, THE SIGNAL GENERATOR SHALL compute lookback percent returns over close (default lookback 20) and emit entry signals when returns exceed the threshold (default 0.05) and exit signals when returns fall below its negative.