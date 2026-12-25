---
id: bawan.backtest.strategies.templates.get-strategy-template
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fetch a strategy template by type
sources:
  - path: bawan-mcp/bawan/backtest/strategies/templates.py
    startLine: 365
    endLine: 382
    digest: sha256:d8b5d65923786370f9067019fbad64e7d2ac6e33e7059879ebd0dcdac50659c7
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

WHEN a caller requests a strategy template by type, THE STRATEGY CATALOG SHALL return the matching template dictionary from the rule-based catalog, and RAISE a ValueError listing the available strategy types when the requested type is unknown.