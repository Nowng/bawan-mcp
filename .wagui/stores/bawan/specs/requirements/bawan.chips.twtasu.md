---
id: bawan.chips.twtasu
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch short and lending sale volumes
sources:
  - path: bawan-mcp/bawan/sources/twse/twtasu.py
    startLine: 47
    endLine: 77
    digest: sha256:b97561767cee89e930a8422e8ed089f26afd62d080a6f2aa39404648b8608bde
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

WHEN a caller requests short-sale (融券賣出) and securities-lending sale (借券賣出) volumes for a date, THE SHORT-LENDING-SALES SOURCE SHALL fetch TWTASU and return every listed security's short and lending volume and value, splitting the combined code-and-name cell and dropping the 合計 summary row, or None when TWSE has none (non-trading day, before 2008-09-26). It raises UpstreamFormatError when the columns changed.

Derives from twsemcp.sources.twse.twtasu.short-lending-sales