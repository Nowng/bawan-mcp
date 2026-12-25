---
id: bawan.marketdata.stock-daily
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query stock monthly daily OHLCV history
sources:
  - path: bawan-mcp/bawan/market_data/history/simple.py
    startLine: 44
    endLine: 68
    digest: sha256:3e7b3b4ef41e359138cbb83524bdafc191c1e17d5ad95346096472dc5d3c5d4e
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

WHEN a caller requests historical daily OHLCV data for a stock number and a YYYYMMDD date, THE BAWAN SERVER SHALL return every trading day of that month — date, open, high, low, close, change, volume, turnover value, and trade count — or a not-found message when no data exists for the month.

Derives from twsemcp.tools.history.stock-day.get-stock-history