---
id: bawan.backtest-service.compare-strategies
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compare multiple strategies on one symbol
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 277
    endLine: 322
    digest: sha256:9666229379f82ccb89e8409ed228eed00627836d2a85aaf45aea26841932ab20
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

WHEN compare_strategies is called, THE BACKTESTING SERVICE SHALL backtest each requested strategy (defaulting to sma_cross, rsi, macd, bollinger, and momentum) under bounded concurrency, record per-strategy failures in the comparison result, and raise ValueError only when no strategy could be backtested.