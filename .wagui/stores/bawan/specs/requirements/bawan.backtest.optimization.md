---
id: bawan.backtest.optimization
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Generate strategy parameter grid by type and level
sources:
  - path: bawan-mcp/bawan/backtest/optimization.py
    startLine: 31
    endLine: 57
    digest: sha256:7868ac8790658973b34210a44c719661c1af5d1cdd0afb8934569fcb303a5ad8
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

WHEN a parameter grid is requested for a strategy type and optimization level, THE BACKTESTING OPTIMIZER SHALL dispatch to the corresponding grid builder and RETURN the parameter search grid for one of the five legacy-supported strategies (sma_cross, rsi, macd, bollinger, momentum), and RAISE ValueError for any other strategy type.

Derives from maverick.backtesting.optimization.generate-param-grid