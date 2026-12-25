---
id: bawan.backtest.strategies.signals.ensemble-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Emit majority-vote ensemble signals
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 363
    endLine: 406
    digest: sha256:0f9e6869356a76e3bc660ef2e0fdbbbb477235056d786c2483c665fe4f9d3319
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

WHEN the ensemble strategy is dispatched, THE SIGNAL GENERATOR SHALL vote across independently computed SMA crossover, RSI, and momentum entry and exit signals (defaults 10/20, RSI period 14, momentum threshold 0.05) and emit entries and exits only when at least two of the three components agree, fill warmup NaN with False, and remain self-contained rather than delegating to the ML StrategyEnsemble class.