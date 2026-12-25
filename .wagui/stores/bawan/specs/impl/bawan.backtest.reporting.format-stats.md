---
id: bawan.backtest.reporting.format-stats
type: impl-note
ears: null
status: confirmed
nature: presentation
origin: inferred
confidence: 0.9
title: Format the stats table rows
sources:
  - path: bawan-mcp/bawan/backtest/reporting.py
    startLine: 143
    endLine: 154
    digest: sha256:5d0a089ab6fa6e7da55b671c7f7b770f38d3fac809ffc64abf45759b3f76c4c7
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

Formats the eight-metric stats dict into (key, text) table rows: num_trades as an integer, percentage metrics with two decimals and a percent sign, and the remaining metrics with three decimals.