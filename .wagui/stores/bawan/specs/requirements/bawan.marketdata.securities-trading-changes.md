---
id: bawan.marketdata.securities-trading-changes
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Securities Trading Changes
sources:
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 113
    endLine: 359
    digest: sha256:bb021234857ad5788b51dbf43f0d635bdacfb2fa20fb099179f5e7fbc97dfac9
    certainty: static
edges: []
review:
  - at: 2026-12-14
    by: agent
    action: create
    note: "P3e gap-fill mining: tool #11 of 13 (market.py:98-104,
      /exchangeReport/TWT85U ListToolSpec)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest market.py:98-104; user authorization
      2026-12-14 "先補 13 個工具再接 P4".
  - at: 2026-12-14
    by: agent
    action: create
    note: "P3e gap-fill mining: tool #11 of 13 (market.py:98-104,
      /exchangeReport/TWT85U ListToolSpec)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest market.py:98-104; user authorization
      2026-12-14 "先補 13 個工具再接 P4".
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests the central-market securities trading-changes table (endpoint /exchangeReport/TWT85U; optional stock-name keyword filter; limit/offset paging), THE BAWAN SERVER SHALL fetch the announcement feed through the list tool factory, apply the stock-name keyword filter when provided, paginate the result, and RETURN one line per stock formatted with its name, code, and periodic-call-auction trading status; IF the feed returns no rows the factory SHALL return its empty-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: ListToolSpec entry at market.py:98-104.