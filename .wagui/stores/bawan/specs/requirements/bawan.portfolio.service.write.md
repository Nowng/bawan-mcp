---
id: bawan.portfolio.service.write
type: requirement
ears: event
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Run the add-position write transaction
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 186
    endLine: 200
    digest: sha256:039782970231b2ed703533819b29a107c6d08975229c31e3f6ce7adfc8fe742d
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

WHEN the write phase of adding a position runs, THE PORTFOLIO SERVICE SHALL lock the portfolio row, re-read current holdings, merge the new shares via the ledger, and upsert the updated position in one serialized transaction.