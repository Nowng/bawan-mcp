---
id: bawan.chips.tdcc-qry-stock
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query one week's distribution by code
sources:
  - path: bawan-mcp/bawan/sources/tdcc/qry_stock.py
    startLine: 81
    endLine: 118
    digest: sha256:7f01d02215d48fa6d982451c04b82335e0ba7816092f6e5acc3cde38f8fc9294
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

WHEN a caller asks for a security's holding distribution in one of the query page's weeks, THE STOCK-QUERY SESSION SHALL POST that week with the one-time token the previous reply issued, RETURN the parsed distribution when the table carries a 合計 row, None when TDCC answers 查無此資料, and raise UpstreamFormatError when the reply carries neither; it reloads the page for a fresh token when the reply has none.

Derives from twsemcp.sources.tdcc.qry-stock.week