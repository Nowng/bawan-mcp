---
id: bawan.backtest.strategy-templates
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Strategy Templates
sources:
  - path: bawan-mcp/bawan/backtest/strategies/templates.py
    startLine: 349
    endLine: 365
    digest: sha256:47b3b6c44f5f198b30d85afe430858d8ee689b83677440526cf3b0622e473eca
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/templates.py
    startLine: 320
    endLine: 337
    digest: sha256:ef2c0a224305150443975da780d94cb2e46247b707b3909efed3beaf059c2e8d
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/templates.py
    startLine: 340
    endLine: 346
    digest: sha256:20be9f251226b9ba04798c2a80c9302d6bcd54ee4520f686f41c6077ade83be9
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
---

WHEN strategy information is requested, THE STRATEGY CATALOG SHALL build and RETURN a typed StrategyCatalogEntry carrying the strategy type, name, description, default parameters, and optimization ranges from its template; unknown types propagate the ValueError from get_strategy_template; WHEN a strategy template is requested by type, THE STRATEGY CATALOG SHALL RETURN the template dictionary (name, description, default parameters, optimization ranges, code) for that type; IF the type is not in the catalog, THEN raise ValueError listing the available strategy types; THE STRATEGY CATALOG SHALL expose the names of all available strategy types (the 12 STRATEGY_TEMPLATES keys) as a list.

Derives from maverick.backtesting.strategies.templates.get-strategy-info, maverick.backtesting.strategies.templates.get-strategy-template, maverick.backtesting.strategies.templates.list-available-strategies