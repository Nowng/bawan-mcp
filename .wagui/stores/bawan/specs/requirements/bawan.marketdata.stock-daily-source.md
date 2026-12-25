---
id: bawan.marketdata.stock-daily-source
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch a stock's daily trading for a month
sources:
  - path: bawan-mcp/bawan/sources/twse/stock_day.py
    startLine: 51
    endLine: 84
    digest: sha256:c7c4853c416855d5b80171e351b90b283e30af4253d85773cea8b8c483d920d0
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

WHEN a caller requests a security's daily trading for a year and month, THE STOCK-DAY SOURCE SHALL fetch STOCK_DAY and return each trading day's volume, value, OHLC prices, published change string and transaction count, with the security name parsed from the title, or None when TWSE has none (unlisted code, no trades that month). It raises UpstreamFormatError when the columns changed.

Derives from twsemcp.sources.twse.stock-day.stock-day-month