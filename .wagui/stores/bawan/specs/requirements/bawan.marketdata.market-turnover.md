---
id: bawan.marketdata.market-turnover
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query monthly market turnover history
sources:
  - path: bawan-mcp/bawan/market_data/history/simple.py
    startLine: 138
    endLine: 164
    digest: sha256:f8a7d19b13865a75e30846e821bb3bd5ddbfc6ebbff8d845bf2c3583eb4e9c9b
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

WHEN a caller queries market turnover with an optional YYYYMMDD date, THE BAWAN SERVER SHALL return the whole month's per-trading-day volume, turnover value, transaction count, and weighted index close and change (defaulting to the current month when no date is given), or a not-found message when the month has no data.

Derives from twsemcp.tools.history.market-turnover.get-market-turnover-history