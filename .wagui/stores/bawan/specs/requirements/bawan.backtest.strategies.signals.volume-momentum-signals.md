---
id: bawan.backtest.strategies.signals.volume-momentum-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Emit volume-confirmed momentum entries and exits
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 263
    endLine: 288
    digest: sha256:8ed684eee4acf46df12811353d527a6d0bdfec8a2dfb3e1ffcc3c11f286b9a66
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

WHEN the volume_momentum strategy is dispatched, THE SIGNAL GENERATOR SHALL combine lookback momentum (default period 20, threshold 0.05) with volume confirmation (default multiplier 1.5): entries require both a momentum surge and volume above the rolling average times the multiplier, exits fire on momentum below the negative threshold or volume under 80% of its average, and the absence of a volume column degrades to plain momentum signals.