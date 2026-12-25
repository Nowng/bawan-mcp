---
id: bawan.marketdata.market-statistics
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Query 5-second order/trade statistics
sources:
  - path: bawan-mcp/bawan/market_data/market/statistics.py
    startLine: 19
    endLine: 55
    digest: sha256:d7ae09f4ff08012029261903245e4c8ab0ab9474f8d78f852206eb43e2269152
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
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller queries the 5-second order and trade statistics with an optional record limit (default 20), THE BAWAN SERVER SHALL return the newest records' cumulative bid/ask order counts and volumes, cumulative trade count, volume, and value — or a no-data message when the feed is empty.

Derives from twsemcp.tools.market.statistics.get-real-time-trading-stats