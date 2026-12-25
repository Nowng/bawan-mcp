---
id: bawan.chips.mi-margn
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch margin and short balances
sources:
  - path: bawan-mcp/bawan/sources/twse/mi_margn.py
    startLine: 90
    endLine: 139
    digest: sha256:c767d3d6d22d527cee75eafb45ff6075ef618343d94820a460e813bb4c7ee02b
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

WHEN a caller requests credit-trading data for a date (YYYYMMDD; empty for the latest trading day), THE MARGIN-BALANCE SOURCE SHALL fetch MI_MARGN and return the market's credit-trading totals plus every listed security's margin and short balances, resolving repeated column names through group-qualified fields, or None when TWSE has none for that day. It raises UpstreamFormatError when the tables are missing or malformed.

Derives from twsemcp.sources.twse.mi-margn.margin-balances