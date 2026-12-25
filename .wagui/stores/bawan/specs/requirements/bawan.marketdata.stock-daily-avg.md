---
id: bawan.marketdata.stock-daily-avg
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query daily closes and monthly average
sources:
  - path: bawan-mcp/bawan/market_data/history/simple.py
    startLine: 77
    endLine: 98
    digest: sha256:4cdcab0ee8ecb61f2b3ab19359d2aa2803998b7913f213ddab671c0538e25446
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

WHEN a caller queries a stock's daily closing prices and monthly average close with an optional YYYYMMDD month (defaulting to the current month), THE BAWAN SERVER SHALL return every trading day's close for that month plus the monthly average close, or a not-found message when no data exists.

Derives from twsemcp.tools.history.stock-day-avg.get-stock-monthly-average