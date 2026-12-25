---
id: bawan.market-data.trading.market.get-abnormal-accumulated-notice-stocks
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Query abnormal accumulated attention notices
sources:
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 252
    endLine: 277
    digest: sha256:a3c199184970bb7a34398178dd273dfe4295964dd03a4881a46a9734a41f8a21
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

WHEN a caller queries abnormal accumulated notice stocks, THE MARKET TRADING TOOL SHALL fetch the announcement notice-transactions feed, drop records with an empty stock code, optionally filter by name keyword, and return a paged list of stocks with the attention criteria they met.