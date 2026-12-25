---
id: bawan.marketdata.exchange-rates
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch the CBC daily exchange-rate table
sources:
  - path: bawan-mcp/bawan/sources/cbc/exchange_rates.py
    startLine: 52
    endLine: 74
    digest: sha256:0baa3a6daa4f7ac786b32c9f6eec7be5e6f77884fa21e1dd452c74ce72ee984e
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

WHEN a caller requests the central bank's daily exchange rates, THE BAWAN SERVER SHALL fetch the whole BP01D01 file over HTTP (cached for one hour) and RETURN the RateTable of every currency rate since 1993, or None when the file holds no currencies or days; a changed JSON shape, row width, date or rate value raises UpstreamFormatError.

Derives from twsemcp.sources.cbc.exchange-rates.exchange-rates