---
id: bawan.backtest.strategies.signals.state-transitions
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Derive entry/exit transitions from held state
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 445
    endLine: 453
    digest: sha256:e1982e2ce5e884c7e12409fe74cbf2dd1fd67ffc05e47a18ba651a2dffb0e5aa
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

Converts a held-state Series into the (entries, exits) transition pair used by signal dispatch: entries fire on flat-to-long transitions and exits on long-to-flat transitions, so a strategy already in the target state emits nothing within one phase.