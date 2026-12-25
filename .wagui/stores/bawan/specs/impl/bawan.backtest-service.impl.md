---
id: bawan.backtest-service.impl
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Implement the run_backtest body
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 181
    endLine: 207
    digest: sha256:ab31bee87bc1c3a0bb7e48b1b7abc4d3e8e9451b2aa04c39d773e0b12024c06b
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

Implements run_backtest: resolves dates with a 365-day default lookback, merges the eleven parameter overrides into strategy defaults, and attaches the analysis.analyze output to the backtest result.