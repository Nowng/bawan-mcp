---
id: bawan.portfolio.service.add-position
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Add or merge shares into a position
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 162
    endLine: 202
    digest: sha256:6e37c270704d132291a4d45b8c4a14f0b2b36c4ca5249c45591446212d1a2ccf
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

WHEN a caller adds a ticker position, THE PORTFOLIO SERVICE SHALL validate the ticker, shares, and price, default the purchase date to today, resolve the sector when missing, and merge the shares into the existing position inside a database-serialized write transaction, returning the updated position.