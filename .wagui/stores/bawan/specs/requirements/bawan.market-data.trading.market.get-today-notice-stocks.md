---
id: bawan.market-data.trading.market.get-today-notice-stocks
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Query today's announced attention stocks
sources:
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 281
    endLine: 316
    digest: sha256:cde691a8befe0c1d178e5fcd5dc3bbc9ad441cc8f0213e95ec21268c605201b3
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

WHEN a caller queries today's notice stocks, THE MARKET TRADING TOOL SHALL fetch the announcement notice feed, drop records with an empty stock code, optionally filter by name keyword, and return a paged list showing announcement count, date, closing price, P/E ratio, and trading attention notes.