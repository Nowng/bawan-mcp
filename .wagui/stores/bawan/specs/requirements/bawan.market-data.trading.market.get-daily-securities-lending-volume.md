---
id: bawan.market-data.trading.market.get-daily-securities-lending-volume
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Query daily lendable short-selling volumes
sources:
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 320
    endLine: 353
    digest: sha256:57dfcfcfa9e9c12e7d8b1b7a3bb0fa3343b2b61ece26533c17b359b59dcb5701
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

WHEN a caller queries daily lendable short-selling volumes, THE MARKET TRADING TOOL SHALL fetch TWT96U and render separate listed (TWSE) and OTC (GRETAI) sections sharing one limit/offset page, skipping sections with no rows and reporting out-of-range only when both markets are past their end.