---
id: bawan.backtest.strategies.templates.list-available-strategies
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: List available strategy types
sources:
  - path: bawan-mcp/bawan/backtest/strategies/templates.py
    startLine: 385
    endLine: 391
    digest: sha256:165955aac6b5c180e0821d2a6d27c65c29c196403f4cbdaa99f078615723141c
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

Returns the list of all strategy type keys in the rule-based strategy catalog.