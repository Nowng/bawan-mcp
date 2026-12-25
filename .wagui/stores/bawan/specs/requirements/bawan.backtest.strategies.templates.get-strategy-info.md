---
id: bawan.backtest.strategies.templates.get-strategy-info
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Get strategy catalog info
sources:
  - path: bawan-mcp/bawan/backtest/strategies/templates.py
    startLine: 394
    endLine: 410
    digest: sha256:09d4f4115a04d1a116b3031c481cf39ea67fa5f2296b791e5e7ad41c3a28512f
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

WHEN a caller asks for information about a strategy type, THE STRATEGY CATALOG SHALL return a StrategyCatalogEntry carrying the template's name, description, default parameters, and optimization ranges, propagating the ValueError for unknown strategy types.