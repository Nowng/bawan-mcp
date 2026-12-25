---
id: bawan.market-data.trading.market.get-market-gain-loss-statistics
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Query market gain/loss securities statistics
sources:
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 222
    endLine: 248
    digest: sha256:1019170803e6d86a400cea495493e0e0d6b36a6f3435c865e35b1d04d20af261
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
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller queries the gain/loss statistics table, THE MARKET TRADING TOOL SHALL fetch the TWSE open-data table and render, per record, the category, date, and counts of rising (with limit-up), falling (with limit-down), unchanged, no-trade, and no-comparison securities.