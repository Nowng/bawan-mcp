---
id: bawan.backtest.strategies.signals.bollinger-bands-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Emit Bollinger band entries and exits
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 173
    endLine: 187
    digest: sha256:30e4d106c64acab18f13e6c1fef7a151b5eb25cfc10f5959051c723903481930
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

WHEN the Bollinger strategy is dispatched, THE SIGNAL GENERATOR SHALL compute upper and lower bands over close (default window 20, alpha 2) and emit entry signals when close crosses down through the lower band and exit signals when close crosses up through the upper band.