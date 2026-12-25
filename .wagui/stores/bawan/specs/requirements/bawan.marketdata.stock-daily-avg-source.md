---
id: bawan.marketdata.stock-daily-avg-source
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch daily closes and monthly average
sources:
  - path: bawan-mcp/bawan/sources/twse/stock_day_avg.py
    startLine: 46
    endLine: 76
    digest: sha256:7e76eed0e8896de02d0fa35d0e9d74b1a516ee5ca5dc4faf30b3a6b4db2a297d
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

WHEN a caller requests a security's daily closes for the month of a date (YYYYMMDD; empty for this month), THE MONTHLY-CLOSES SOURCE SHALL fetch STOCK_DAY_AVG and return the per-day closes plus the separately labelled 月平均收盤價 row as the month's average, or None when TWSE has none (unlisted code, no trades that month). It raises UpstreamFormatError when the reply is malformed.

Derives from twsemcp.sources.twse.stock-day-avg.monthly-closes