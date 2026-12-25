---
id: bawan.marketdata.taiex-index-history
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query TAIEX daily OHLC history
sources:
  - path: bawan-mcp/bawan/market_data/history/simple.py
    startLine: 107
    endLine: 129
    digest: sha256:53f75ab5c4ee4016558ac18644f2758c30601cde2f9667c3c32328fc088a515d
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

WHEN a caller queries the weighted stock index (TAIEX) daily history with an optional YYYYMMDD date (defaulting to the current month), THE BAWAN SERVER SHALL return every trading day of that month with ROC-dated open, high, low, and close index values, or a not-found message when the month has no data.

Derives from twsemcp.tools.history.taiex-index-history.get-taiex-index-history