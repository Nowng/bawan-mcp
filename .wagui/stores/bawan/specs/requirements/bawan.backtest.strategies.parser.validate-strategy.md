---
id: bawan.backtest.strategies.parser.validate-strategy
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Validate strategy configuration
sources:
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 361
    endLine: 379
    digest: sha256:431f0464b2daf14c9bc89e98031b80f1f3f46696e7bba1a293029fcc99733b71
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

WHEN a strategy configuration is validated, THE STRATEGY PARSER SHALL return True only if the configuration's strategy_type is one of the known strategy templates and every parameter required by that template is present; otherwise it returns False.