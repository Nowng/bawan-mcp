---
id: bawan.marketdata.tpex-trading-stock
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch a stock's daily trading for a month
sources:
  - path: bawan-mcp/bawan/sources/tpex/trading_stock.py
    startLine: 57
    endLine: 93
    digest: sha256:65f809ff7758842d85bbb546d57724989317bb9819930eae87a8dcbb38af5d04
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

WHEN a caller requests one OTC security's daily trading for a calendar month, THE TRADING-STOCK SOURCE SHALL fetch TPEx's afterTrading/tradingStock reply, accept either volume column name (成交張數 from 2025-01, 成交仟股 before) and RETURN each day's lots, value in NT$ thousands, OHLC, published change and transaction count, or None when TPEx has none (not an OTC code, no trades that month). It raises UpstreamFormatError when the reply's shape, columns or date format changed.

Derives from twsemcp.sources.tpex.trading-stock.trading-stock-month