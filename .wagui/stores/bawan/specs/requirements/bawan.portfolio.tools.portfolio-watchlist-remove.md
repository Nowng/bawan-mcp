---
id: bawan.portfolio.tools.portfolio-watchlist-remove
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Remove a symbol from a watchlist
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 416
    endLine: 425
    digest: sha256:ac22b12d5c33c3ead1d00a452dec42b2cb42d71cb47df08f595d5424123a5aea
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

WHEN a caller removes a ticker symbol from a watchlist, THE PORTFOLIO TOOL SHALL delete the matching entries via the service and return the result with status success or error.