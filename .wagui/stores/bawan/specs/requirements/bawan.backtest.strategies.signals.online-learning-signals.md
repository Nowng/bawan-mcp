---
id: bawan.backtest.strategies.signals.online-learning-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Emit adaptive-threshold online learning signals
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 291
    endLine: 318
    digest: sha256:150a97d4bb1dceb6266770daf13ba4757cddf34e4a28091838ccfeccc9b986e4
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

WHEN the online_learning strategy is dispatched, THE SIGNAL GENERATOR SHALL compute lookback momentum (default 20) against thresholds adapted by the learning rate (default 0.01) times rolling standard deviation around the rolling mean of returns, emit entries above the upper threshold and exits below the lower one, fill warmup NaN with False, and remain a self-contained pandas computation rather than delegating to the ML OnlineLearningStrategy class.