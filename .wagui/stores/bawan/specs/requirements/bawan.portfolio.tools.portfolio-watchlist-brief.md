---
id: bawan.portfolio.tools.portfolio-watchlist-brief
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Get intelligence brief for a watchlist
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 428
    endLine: 438
    digest: sha256:1441b373c104f4f6f557742c461cad4335a891e24b7f9af0b4f21034715fa77e
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests a watchlist brief, THE PORTFOLIO TOOL SHALL return notes, days on watchlist, and the current market-data price for every symbol on the watchlist, with status success or error.