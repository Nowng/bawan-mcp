---
id: bawan.backtest.strategies.signals.bbands-breakout-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Emit Bollinger breakout hold-state signals
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 456
    endLine: 476
    digest: sha256:e49dba8fc88c69c91af3b83167e43b764508f4a782fd9f946e6e91c2acc32784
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

WHEN the bbands_breakout strategy is dispatched, THE SIGNAL GENERATOR SHALL reject a non-positive alpha with ValueError, compute bands over close (default window 20, alpha 2.0), go long while close is above the upper band and flat once close drops back below the middle band while holding in between, and return the resulting flat-to-long and long-to-flat transitions.