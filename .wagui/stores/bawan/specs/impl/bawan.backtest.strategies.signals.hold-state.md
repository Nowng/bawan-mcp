---
id: bawan.backtest.strategies.signals.hold-state
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Convert entry/exit events to held state
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 431
    endLine: 442
    digest: sha256:c1770b57c7d6319dbfc7d83b7454abd81c7d02320351a78c2e2487d953f719de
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

Converts entry and exit event Series into a held boolean position state: starts flat, entry events set long, exit events set flat, and bars in between hold the previous state; if both fire on the same bar the exit wins (conservative flat), and the output contains no NaN.