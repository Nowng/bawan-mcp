---
id: bawan.backtest-service.init
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Initialize with market data source and settings
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 91
    endLine: 97
    digest: sha256:d75277a925459586b28560523e187acefd7b8b392140daebb8f01a0ce80a32b8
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

Stores the injected PriceHistorySource market-data source and resolves settings from the given BacktestingSettings or the shared get_backtesting_settings() default.