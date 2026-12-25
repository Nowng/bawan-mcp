---
id: bawan.marketdata.otc-history
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: OTC Daily History & Flows
sources:
  - path: bawan-mcp/bawan/market_data/otc/history.py
    startLine: 105
    endLine: 157
    digest: sha256:e690dc99978b4d96882ad460e784cb48f7c30e38a1a9b4960a30c7430a4ffc8d
    certainty: static
  - path: bawan-mcp/bawan/market_data/otc/history.py
    startLine: 60
    endLine: 101
    digest: sha256:cd45c29b0b8538eed9b83df376289e16a009060e64b3b912f8596a396f791f26
    certainty: static
  - path: bawan-mcp/bawan/market_data/otc/history.py
    startLine: 34
    endLine: 56
    digest: sha256:0e04db66e8e95aa35ba3797cf6b661fc3ed5139156a2e12fde407da39ed0067b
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

WHEN a caller queries OTC three-major-institutional net buy/sell with an optional date, stock code, name, category, sort key, side, limit and offset, THE BAWAN SERVER SHALL fetch the flows for the latest or a past trading day, map the category to a security section, filter, rank by the chosen investor and side, and render foreign (excluding and separately the dealer), investment-trust, and dealer flows with the three-institution total; WHEN a caller queries OTC margin (融資) and short-selling (融券) balances with an optional date, stock code, name, limit and offset, THE BAWAN SERVER SHALL fetch the latest or a past trading day's balances, filter by code or name, render each stock's margin and short balances with usage rates and limits plus the offset figure, and append whole-market totals only when no per-stock filter is applied; WHEN a caller queries an OTC stock's daily trading information for a specified month with a stock code and a date in that month, THE BAWAN SERVER SHALL return every trading day of that month with open/high/low/close, change, volume in lots, value in thousands of NTD, and trade count, or report that no data exists for that code and month.

Derives from twsemcp.tools.otc.history.get-otc-institutional, twsemcp.tools.otc.history.get-otc-margin-balance, twsemcp.tools.otc.history.get-otc-stock-history