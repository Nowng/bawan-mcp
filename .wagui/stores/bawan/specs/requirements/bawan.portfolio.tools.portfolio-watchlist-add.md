---
id: bawan.portfolio.tools.portfolio-watchlist-add
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Add a symbol to a watchlist
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 401
    endLine: 413
    digest: sha256:0d094d13a9e8fa89aac61043302e2d714575c21132bd3df7928dd550cbab50f4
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

WHEN a caller adds a ticker symbol to an existing watchlist, THE PORTFOLIO TOOL SHALL append the entry via the service — repeat calls for the same symbol add another entry rather than replacing it — returning the result with status success or error.