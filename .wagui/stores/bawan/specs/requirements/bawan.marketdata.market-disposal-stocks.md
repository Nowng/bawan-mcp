---
id: bawan.marketdata.market-disposal-stocks
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Market Disposal Stocks
sources:
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 73
    endLine: 78
    digest: sha256:3d787d4fbf9f4f806554d6b45a1e5ca81ffaeb9846361adc3bfcf24cb83b4a0e
    certainty: static
edges: []
review:
  - at: 2026-12-14
    by: agent
    action: create
    note: "P3e gap-fill mining: tool #3 of 13 (basic_info.py:50-56,
      /announcement/punish ListToolSpec)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest basic_info.py:50-56; user authorization
      2026-12-14 "先補 13 個工具再接 P4".
  - at: 2026-12-14
    by: agent
    action: create
    note: "P3e gap-fill mining: tool #3 of 13 (basic_info.py:50-56,
      /announcement/punish ListToolSpec)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest basic_info.py:50-56; user authorization
      2026-12-14 "先補 13 個工具再接 P4".
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests the stocks the central market has announced as under disposal (endpoint /announcement/punish; optional stock-name keyword filter; limit/offset paging), THE BAWAN SERVER SHALL fetch the disposal-announcement feed through the list tool factory, apply the stock-name keyword filter when provided, paginate the result, and RETURN one line per stock formatted as name, code, disposal measures, and disposal reasons; IF the feed returns no rows the factory SHALL return its empty-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: ListToolSpec entry at basic_info.py:50-56.