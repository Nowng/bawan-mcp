---
id: bawan.backtest.strategies-base
type: requirement
ears: ubiquitous
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Define the signal-generation contract
sources:
  - path: bawan-mcp/bawan/backtest/strategies/base.py
    startLine: 30
    endLine: 39
    digest: sha256:3880e73ee6ab83fdf7cb0cf5d57cda56661fcdc5cead3cde19d4c18c30e01721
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

THE STRATEGY SHALL expose an abstract generate_signals operation that every concrete strategy implements, producing entry and exit signals as boolean Series over OHLCV price data.

Derives from maverick.backtesting.strategies.base.generate-signals