---
id: bawan.backtest-service.settings
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Expose the resolved backtesting settings
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 100
    endLine: 101
    digest: sha256:4b0559cb6891b8351b983bad5fa3013de18f1c4c512e813d118a53f6a045e470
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

Returns the BacktestingSettings resolved at construction time.