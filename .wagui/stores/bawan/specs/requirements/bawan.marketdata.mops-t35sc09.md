---
id: bawan.marketdata.mops-t35sc09
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch MOPS treasury buyback summary
sources:
  - path: bawan-mcp/bawan/sources/mops/t35sc09.py
    startLine: 70
    endLine: 111
    digest: sha256:42839e4a3370c1bc02638a1c738943efdc493726eb26275f50f51c04e2dcb2eb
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

WHEN a caller requests the buybacks a board resolved on within a CE date range for a market (sii / otc / rotc / pub), THE BAWAN SERVER SHALL POST the legacy ajax_t35sc09 page, flatten its repeated two-row headers and RETURN every buyback row in MOPS's order, or None when the page says 查無所需資料; a page without the table or a changed header raises UpstreamFormatError.

Derives from twsemcp.sources.mops.t35sc09.treasury-buybacks