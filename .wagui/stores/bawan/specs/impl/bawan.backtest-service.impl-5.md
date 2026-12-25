---
id: bawan.backtest-service.impl-5
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Implement the list_strategies body
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 335
    endLine: 364
    digest: sha256:080cd04773b49c0ec58fc7a8224c66a2069234ca59a83ca003ba0af7c16f178b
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

Implements list_strategies: validates the optional strategy_name against the available types, collects get_strategy_info for each type, and assembles the StrategyCatalog with its fixed category groupings and total count.