---
id: bawan.market-data.trading.market.get-top-20-volume-stocks
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Query top-20 daily volume stocks with paging
sources:
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 122
    endLine: 167
    digest: sha256:8907ddd0f409300754aa6c98952e66cd838e3e39c60b5331c4c1beb8d1650c82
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

WHEN a caller queries the top-20 volume stocks, THE MARKET TRADING TOOL SHALL fetch MI_INDEX20, optionally filter by stock-name keyword, and return a paged ranked list (limit/offset) showing rank, volume, trade count, closing price, and change, with no-data, no-matching-data, and out-of-range messages as appropriate.