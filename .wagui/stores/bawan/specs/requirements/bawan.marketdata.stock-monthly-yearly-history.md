---
id: bawan.marketdata.stock-monthly-yearly-history
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Stock Monthly & Yearly History
sources:
  - path: bawan-mcp/bawan/market_data/history/monthly_yearly.py
    startLine: 27
    endLine: 51
    digest: sha256:0085c19e0d6b1941c7077135c571523ed3849ffd4b0b4034d473a929eafc79d0
    certainty: static
  - path: bawan-mcp/bawan/market_data/history/monthly_yearly.py
    startLine: 55
    endLine: 83
    digest: sha256:0cc161cc6fc91cc248e2682f37fdaf38f6bf332449fc0d46b407dfc1d72ae080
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

WHEN a caller queries a stock's monthly trading information with a stock number and an optional date whose year selects the target year (defaulting to the current year), THE BAWAN SERVER SHALL return one row per month with high, low, weighted average price, volume, turnover value, trade count, and turnover rate, or a not-found message when no data exists; WHEN a caller queries a stock's yearly trading history, THE BAWAN SERVER SHALL return one row per year — highest and lowest prices with their dates, average close, volume, turnover value, and trade count — anchored at the current Taipei date so the latest year is never dropped, or a not-found message when no data exists.

Derives from twsemcp.tools.history.stock-monthly-yearly-history.get-stock-monthly-trading, twsemcp.tools.history.stock-monthly-yearly-history.get-stock-yearly-trading