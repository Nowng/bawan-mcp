---
id: bawan.portfolio.service.clear-portfolio
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Clear all positions of a portfolio
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 231
    endLine: 239
    digest: sha256:45373bfe8562ece204b5ce15e2e7140ec56ac54794dd4a7176d099a6011f35db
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

WHEN a caller clears a portfolio, THE PORTFOLIO SERVICE SHALL delete all of its positions in one database-serialized write transaction and return the number of removed rows.