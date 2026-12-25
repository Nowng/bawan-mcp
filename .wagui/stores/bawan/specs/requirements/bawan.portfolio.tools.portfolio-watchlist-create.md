---
id: bawan.portfolio.tools.portfolio-watchlist-create
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Create a uniquely named watchlist
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 388
    endLine: 398
    digest: sha256:74711195f3b6cb50d307291c5774bcb0aade1ba31f84f787bac00d1da2e27a40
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

WHEN a caller creates a watchlist, THE PORTFOLIO TOOL SHALL create a new named watchlist whose name must be unique, returning the created record with status success or an error status.