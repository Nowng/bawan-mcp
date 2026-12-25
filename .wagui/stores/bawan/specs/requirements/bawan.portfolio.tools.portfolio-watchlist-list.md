---
id: bawan.portfolio.tools.portfolio-watchlist-list
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: List saved watchlists
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 375
    endLine: 385
    digest: sha256:b814dae2e915cdc8478344f1d3b672a4ff3c2c624a42b4f0d055eaa4331a3c6f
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

WHEN a caller lists watchlists, THE PORTFOLIO TOOL SHALL return every saved watchlist's IDs, names, and descriptions in creation order with its count, or an error status on failure.