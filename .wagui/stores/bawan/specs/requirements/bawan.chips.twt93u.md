---
id: bawan.chips.twt93u
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch short-sale and lending balances
sources:
  - path: bawan-mcp/bawan/sources/twse/twt93u.py
    startLine: 86
    endLine: 122
    digest: sha256:3b61a4857e96431827d3283f25ebb3bc8671004625a43e1c7c649cdfa00be7f9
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

WHEN a caller requests short-sale (融券) and securities-lending sale (借券賣出) balances for a date, THE SHORT-LENDING-BALANCE SOURCE SHALL fetch TWT93U and return every listed security's balances, resolving columns by group and name, honoring both the pre- and post-2012-03-19 lending layouts and skipping 合計 summary rows, or None when TWSE has none. It raises UpstreamFormatError when the columns changed.

Derives from twsemcp.sources.twse.twt93u.short-sale-lending-balances