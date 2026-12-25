---
id: bawan.marketdata.suspended-day-trading-announcement
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Suspended Day-Trading Announcement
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
    note: "P3e gap-fill mining: tool #9 of 13 (market.py:32-38,
      /exchangeReport/TWTBAU1 ListToolSpec)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest market.py:32-38; user authorization
      2026-12-14 "先補 13 個工具再接 P4".
  - at: 2026-12-14
    by: agent
    action: create
    note: "P3e gap-fill mining: tool #9 of 13 (market.py:32-38,
      /exchangeReport/TWTBAU1 ListToolSpec)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest market.py:32-38; user authorization
      2026-12-14 "先補 13 個工具再接 P4".
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests the securities suspended from same-day buy-then-sell day-trading offset in the central market, per the suspension announcement table (endpoint /exchangeReport/TWTBAU1; optional stock-name keyword filter; limit/offset paging), THE BAWAN SERVER SHALL fetch the announcement feed through the list tool factory, apply the stock-name keyword filter when provided, paginate the result, and RETURN one line per stock formatted with its name, code, and suspension date; IF the feed returns no rows the factory SHALL return its empty-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: ListToolSpec entry at market.py:32-38.