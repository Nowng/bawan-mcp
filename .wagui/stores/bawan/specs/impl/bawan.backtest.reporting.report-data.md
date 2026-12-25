---
id: bawan.backtest.reporting.report-data
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Carry normalized report inputs
sources:
  - path: bawan-mcp/bawan/backtest/reporting.py
    startLine: 55
    endLine: 61
    digest: sha256:30447877063932a918906911c5c1e893bcf7cf7196958f841021f93752a07a8b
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

A NamedTuple carrying the normalized report inputs: the eight-metric stats dict plus the equity, drawdown, and per-bar return Series.